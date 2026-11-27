#region License Information (GPL v3)

/*
    ShareX - A program that allows you to take screenshots and share any file type
    Copyright (c) 2007-2026 ShareX Team

    This program is free software; you can redistribute it and/or
    modify it under the terms of the GNU General Public License
    as published by the Free Software Foundation; either version 2
    of the License, or (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program; if not, write to the Free Software
    Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.

    Optionally you can also view the license at <http://www.gnu.org/licenses/>.
*/

#endregion License Information (GPL v3)

#nullable enable

using Avalonia.Controls;
using Avalonia.Input;
using SonaShare.AvaloniaUI.Theming;
using SonaShare.HelpersLib;
using SonaShare.Localization;
using System;
using System.Collections.Generic;
using System.IO;
using AvaloniaBitmap = Avalonia.Media.Imaging.Bitmap;
using DrawingBitmap = SkiaSharp.SKBitmap;

namespace SonaShare;

public partial class AboutWindow : Window
{
    private readonly AvaloniaBitmap _logoBitmap;
    private readonly SonaShareClickerControl _clicker;
    private UpdateChecker? _updateChecker;
    private bool _updateChecked;

    public AboutWindow()
    {
        InitializeComponent();
        RequestedThemeVariant = ThemeManager.GetCurrentTheme();

        using DrawingBitmap logo = SonaShareResources.Logo;
        using Stream logoStream = logo.GetStream();
        logoStream.Position = 0;
        _logoBitmap = new AvaloniaBitmap(logoStream);
        LogoImage.Source = _logoBitmap;
        _clicker = new SonaShareClickerControl(new SonaShareClickerState(),
            LogoImage, ClickerOverlay, ClickerParticleOverlay, SectionsViewer, ClickerHost, AboutPanel.Background,
            [BrandText, ProductNameText, AboutDetailsPanel, CopyrightText]);

        ProductNameText.Text = ApplicationInfo.Title;
        CopyrightText.Text = Strings.AboutWindow_Copyright;
        SectionsControl.ItemsSource = CreateSections();

#if STEAM
        BuildText.Text = Strings.AboutWindow_SteamBuild;
        BuildText.IsVisible = true;
#elif MicrosoftStore
        BuildText.Text = Strings.AboutWindow_MicrosoftStoreBuild;
        BuildText.IsVisible = true;
#else
        if (!SystemOptions.DisableUpdateCheck)
        {
            UpdatePanel.IsVisible = true;
            UpdateStatusText.Text = Strings.AboutWindow_CheckingForUpdates;
        }
#endif

        Opened += OnOpened;
        Closed += (_, _) =>
        {
            _clicker.Dispose();
            _logoBitmap.Dispose();
        };
        KeyDown += OnWindowKeyDown;
    }

    private async void OnOpened(object? sender, EventArgs e)
    {
        Activate();

        if (!UpdatePanel.IsVisible || _updateChecked)
        {
            return;
        }

        _updateChecked = true;
        _updateChecker = ApplicationState.UpdateManager.CreateUpdateChecker();
        await _updateChecker.CheckUpdateAsync();

        UpdateProgress.IsVisible = false;

        switch (_updateChecker.Status)
        {
            case UpdateStatus.UpdateCheckFailed:
                UpdateStatusText.Text = Strings.AboutWindow_UpdateCheckFailed;
                break;
            case UpdateStatus.UpdateAvailable:
                UpdateStatusText.IsVisible = false;
                UpdateAvailableButton.Content = Strings.AboutWindow_NewVersionAvailable;
                UpdateAvailableButton.IsVisible = true;
                break;
            case UpdateStatus.UpToDate:
                UpdateStatusText.Text = Strings.AboutWindow_UpToDate;
                break;
        }
    }

    private async void OnUpdateAvailableClick(object? sender, Avalonia.Interactivity.RoutedEventArgs e)
    {
        if (_updateChecker == null)
        {
            return;
        }

        await UpdateMessageWindow.StartAsync(_updateChecker);
    }

    private void OnLinkClick(object? sender, Avalonia.Interactivity.RoutedEventArgs e)
    {
        if (sender is HyperlinkButton { DataContext: AboutLinkItem item })
        {
            URLHelpers.OpenURL(item.Uri.AbsoluteUri);
        }
    }

    private void OnWindowKeyDown(object? sender, KeyEventArgs e)
    {
        if (e.Key == Key.Escape)
        {
            e.Handled = true;
            Close();
        }
    }

    private static IReadOnlyList<AboutSection> CreateSections()
    {
        return
        [
            new AboutSection(Strings.AboutWindow_Links,
            [
                Link(Strings.AboutWindow_ProjectPage, Links.GitHub),
                Link("Check for updates", Links.Releases),
                Link("SonaShare server", Links.SonaShareServer),
                Link(Strings.AboutWindow_PrivacyPolicy, Links.PrivacyPolicy)
            ]),
            // Attribution required by good practice for a GPL-3.0 fork. Do not remove.
            new AboutSection("Based on ShareX (GPL-3.0)",
            [
                Link("ShareX", Links.Upstream),
                Link("License (GPL-3.0)", Links.UpstreamLicense),
                Link("ShareX Team: Jaex", Links.Jaex),
                Link("ShareX Team: McoreD", Links.McoreD)
            ])
        ];
    }

    private static AboutLinkItem Link(string label, string url) => new(label, url, new Uri(url));
}

public sealed record AboutSection(string Title, IReadOnlyList<AboutLinkItem> Items);

public sealed record AboutLinkItem(string Label, string DisplayText, Uri Uri);
