var launchers = [
  "applications:solos-trading-browser.desktop",
  "applications:solos-pumpfun.desktop",
  "applications:solos-dexscreener.desktop",
  "applications:solos-jupiter.desktop",
  "applications:solos-solscan.desktop",
  "applications:solos-x.desktop",
  "applications:solos-telegram.desktop",
  "applications:solos-discord.desktop",
  "applications:firefox-esr.desktop",
  "applications:org.kde.dolphin.desktop",
  "applications:org.kde.konsole.desktop",
  "applications:org.keepassxc.KeePassXC.desktop",
  "applications:solos-shield.desktop"
];
panels().forEach(function (p) {
  try { p.lengthMode = "fit"; } catch (e) {}
  try { p.alignment = "center"; } catch (e) {}
  try { p.floating = true; } catch (e) {}
  try { p.height = 52; } catch (e) {}
  p.widgets().forEach(function (w) {
    try {
      if (w.type == "org.kde.plasma.icontasks" || w.type == "org.kde.plasma.taskmanager") {
        w.currentConfigGroup = ["General"];
        w.writeConfig("launchers", launchers);
        w.reloadConfig();
      }
      if (w.type == "org.kde.plasma.kickoff") {
        w.currentConfigGroup = ["General"];
        w.writeConfig("icon", "/usr/share/solos/icons/solos-logo.svg");
        w.reloadConfig();
      }
    } catch (e) {}
  });
});
