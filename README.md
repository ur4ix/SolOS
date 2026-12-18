<p align="center">
  <img src="assets/banner.png" alt="SolOS" width="100%">
</p>

<p align="center">
  <b>A hardened Linux desktop for Solana traders.</b><br>
  Fake sites don't open. Swapped addresses get caught. Your trading stays separate from everything else.
</p>

https://github.com/user-attachments/assets/81da67ca-22ad-4d01-8a0b-bffb36b57a59

<p align="center">
  <img src="https://img.shields.io/badge/based%20on-Debian%2013-A81D33?logo=debian&logoColor=white">
  <img src="https://img.shields.io/badge/desktop-KDE%20Plasma-1D99F3?logo=kde&logoColor=white">
  <img src="https://img.shields.io/badge/telemetry-none-63F5C8">
  <img src="https://img.shields.io/badge/HTTPS-post--quantum-B7A4FF">
  <img src="https://img.shields.io/badge/license-MIT-4A3B7A">
</p>

<p align="center">
  <a href="#-quick-start">Quick start</a> •
  <a href="#-solos-shield">Shield</a> •
  <a href="#-dont-trust-verify">Verify</a> •
  <a href="#-roadmap">Roadmap</a> •
  <a href="docs/README.ru.md">Русский</a>
</p>

---

## Why

Most traders who get drained aren't hacked by geniuses. They click a fake `pump-fun.live` link
in a reply, paste an address that malware quietly swapped, or install a "wallet" extension that
isn't one. All of this happens on a Windows machine that also runs games, cracked software and
50 random extensions.

**SolOS is a separate, locked-down system just for trading.** Boot it from USB, install it
in a VM or on a spare drive, and trench from a machine that is built to say *no*.

<p align="center">
  <img src="assets/shield-demo.gif" alt="SolOS Shield demo" width="800">
</p>

## 👋 First boot

A short guide opens on first login and walks you through setup: installing to disk, the three
browsers, adding your wallet and what Shield does.

<p align="center">
  <img src="assets/welcome.png" alt="SolOS welcome guide" width="100%">
</p>

## 🛡 SolOS Shield

### Phishing filter for the whole system
- **~477,000 known scam domains** are blocked at the DNS level: fake pump.fun clones,
  "claim your airdrop" pages, wallet drainers
- Works in **every** browser and app, not just one extension
- Lists from [ScamSniffer](https://github.com/scamsniffer/scam-database) and
  [MetaMask](https://github.com/MetaMask/eth-phishing-detect), refreshed **every 6 hours**
- A fresh copy is built into the ISO, so you're protected from the very first boot
- DNS goes through malware-blocking resolvers ([Quad9](https://quad9.net) and Cloudflare `1.1.1.2`),
  with your network's own DNS as a fallback for hotels, cafés and ISPs that block public DNS
- Real sites (pump.fun, Jupiter, DEX Screener, Phantom, Solscan…) are allow-listed and never blocked

### Clipboard Guard
- **Clipper malware**: you copy your address and malware instantly swaps it for the attacker's.
  Shield catches the swap, **puts your address back** and alerts you
- **Persistent hijacker**: if something keeps swapping addresses, Shield stops fighting it and tells you
  straight: *this machine is infected, don't send funds from it*
- **Address poisoning**: warns when a copied address only *looks like* one you used recently
  (same first or last 4 characters)
- Every copied address flashes as `ABCD…WXYZ` so you can compare it with what you paste

```bash
solos-shield status            # protection status
solos-shield check <url>       # is this site a known scam?
solos-shield update            # refresh the lists now
solos-shield block <domain>    # block a domain
solos-shield allow <domain>    # never block a domain
```

## ⚛ Post-quantum encrypted connections

Every SolOS browser uses hybrid post-quantum key exchange (X25519 + ML-KEM-768) for HTTPS, and SolOS
locks it on with browser policy so it can't be switched off. Traffic recorded today can't be decrypted
later by a future quantum computer, the so-called *harvest now, decrypt later* attack. It kicks in
whenever the site supports it, which already covers a large share of the web.

Check it yourself: `solos-shield status` performs a real post-quantum TLS handshake and shows the result.

> This protects your **connections**, not your wallet keys. Solana signatures aren't quantum-resistant,
> and no operating system can change that.

## 🔒 Hardened by default

| | Typical Windows PC | SolOS |
|---|---|---|
| Fake sites | Open normally | Blocked system-wide |
| Swapped addresses | Silent | Caught and restored |
| Browser extensions | Anything | Only uBlock Origin Lite, Phantom, Solflare |
| Trading vs browsing | Same browser | Separate, isolated trading browser |
| Incoming connections | Often open | Firewall blocks everything |
| Disk encryption | Optional, often off | One checkbox in the installer |
| Telemetry | Lots | None |
| Post-quantum HTTPS | Up to the browser | Locked on by policy |

**Also included:**
- Two browsers: Chromium for trading (isolated profile, wallet lives only here) and Firefox for everything else
- The trading browser: HTTPS only, no saved passwords, no autofill, no pop-ups
- `ufw` firewall (deny all incoming), AppArmor, hardened kernel and network settings
- Automatic security updates
- Unneeded network services disabled (avahi, cups-browsed, ssh)
- Ledger and Trezor work out of the box
- KeePassXC password manager

## 🖥 Trader desktop

KDE Plasma with a pixel-art look: night-sky wallpaper, a custom pixel icon set, a centered dock
and a boot splash, lock screen and installer in the same style.

- **Trading apps**: Pump.fun, DEX Screener, Jupiter, Solscan open as app windows in the isolated trading profile
- **Social apps**: X, Telegram and Discord open in a *separate* social profile, so a link someone drops in a chat never
  lands in the browser that holds your wallet
- **Trading Browser**: a full window of the trading profile, for installing Phantom/Solflare and using your wallet
- **SolOS Token** shortcut on the desktop opens the community token on pump.fun
- **Welcome guide** on first login walks you through setup

## 🚀 Quick start

<p align="center">
  <a href="https://github.com/ur4ix/SolOS/releases/latest"><img src="https://img.shields.io/badge/Download-SolOS%20ISO-63F5C8?style=for-the-badge&logo=linux&logoColor=0D0A1C&labelColor=B7A4FF" alt="Download SolOS ISO"></a>
</p>

1. Download **both** `SolOS.part1.rar` and `SolOS.part2.rar` plus `SHA256SUMS` from the
   [latest release](https://github.com/ur4ix/SolOS/releases/latest).
   The ISO is 2.5 GB and GitHub allows 2 GB per file, so it comes in two parts.
2. Put both parts in one folder and open `SolOS.part1.rar` with WinRAR or 7-Zip
   (Linux: `unrar x SolOS.part1.rar`). You get the `.iso`.
   Then check the hash:
   - Linux/macOS: `sha256sum -c SHA256SUMS`
   - Windows: `Get-FileHash SolOS-*.iso -Algorithm SHA256` and compare with `SHA256SUMS`
3. Run it:
   - **VM**: VirtualBox / VMware → new VM → Linux / Debian 64-bit → 4 GB RAM, 30 GB disk → attach the ISO.
     In VirtualBox set **Display → Graphics Controller: VBoxSVGA** and turn **3D acceleration off**
     (the default VMSVGA adapter gives a black screen with current Linux kernels)
   - **Real PC**: write the ISO to a USB stick with [balenaEtcher](https://etcher.balena.io) or Rufus and boot from it
4. Try it live (user `trencher`, password `live`), then click **Install** for a permanent setup.
   Tick **Encrypt system** in the installer.

> 💡 A VM is convenient, but if your main Windows is already infected, malware on it can see inside
> the VM. For real safety, use a spare drive or a separate machine.

## 🔍 Don't trust, verify

Security tools for crypto are a favourite way to steal wallets. So don't take our word for anything:

- **Everything is here.** Every package, script and setting that goes into the ISO is in this repo.
  No binaries, no hidden installers.
- **Build it yourself** and compare the result with the release:
  ```bash
  # on Debian 13
  git clone https://github.com/ur4ix/SolOS && cd SolOS
  sudo ./build.sh        # ISO + SHA256SUMS appear in out/
  ```
- **SolOS never touches your keys.** No preinstalled wallets, no custom extensions. Install Phantom or
  Solflare yourself from the official store.
- **The only connections SolOS itself makes:**
  | Where | Why |
  |---|---|
  | Debian mirrors | System updates |
  | `raw.githubusercontent.com` | Downloading scam-domain lists |
  | Quad9 (`9.9.9.9`), Cloudflare (`1.1.1.2`), your network's DNS | DNS |
  | Chrome Web Store | Installing uBlock Origin Lite and wallet extensions |
  | `pq.cloudflareresearch.com` | Post-quantum test, only when you run `solos-shield status` |

## 📁 Project layout

```
build.sh                    one-command ISO build
auto/                       live-build settings
config/package-lists/       packages in the image
config/hooks/normal/        security, branding and Shield setup scripts
config/includes.chroot/     files copied into the system as-is
  etc/solos/                Shield config, allow/block lists
  usr/lib/solos-shield/     blocklist updater, Clipboard Guard
  etc/chromium/policies/    trading browser lockdown
  usr/share/solos/welcome/  first-boot guide
  usr/share/icons/SolOS/    pixel icon theme
tools/                      README banner and demo GIF generators, vm-paste.ps1 (types text into a VirtualBox VM)
```

## 🗺 Roadmap

- [x] Hardened Debian 13 + KDE base
- [x] SolOS Shield: phishing filter + Clipboard Guard
- [x] Post-quantum HTTPS locked on in every browser
- [x] Pixel-art desktop, boot splash, lock screen, installer and first-boot guide
- [ ] **$100K mcap — Burner Mode**: boot into a RAM-only session with a throwaway wallet,
      sweep everything to your main wallet with one click, nothing left on disk after shutdown
- [ ] **$250K mcap — Panic button + Stream mode**: one hotkey closes the trading browser, clears the clipboard and locks the screen;
      stream mode hides balances and addresses on screen
- [ ] **$500K mcap — Desktop widget**: SOL price, priority fees and network status on the desktop

## 🪙 $SOLOS

SolOS has a community token on Solana.

**CA:** `CugJpxEfMAWdLDQnfGo7MxHeittHFZ9NFmieWw5SoLoS`

<a href="https://pump.fun/coin/CugJpxEfMAWdLDQnfGo7MxHeittHFZ9NFmieWw5SoLoS"><img src="https://img.shields.io/badge/pump.fun-view%20token-63F5C8?style=for-the-badge"></a>

> ⚠️ The only official contract address is the one in this README and in our pinned post.
> Shield never requires holding the token — every protection is free for everyone.
>
> The token is a community/meme token. It is not an investment, carries no rights or promises
> of returns, and its price can go to zero.

## ❓ FAQ

**Does SolOS stop rug pulls?**
No. Shield protects your **wallet and machine**: phishing sites, swapped addresses, bad extensions.
It can't tell you whether a token's dev will dump. Do your own research.

**Is it 100% safe?**
Nothing is. SolOS removes the most common ways traders lose funds. Keep serious money on a
hardware wallet and never share your seed phrase.

**Can I use my Phantom wallet?**
Yes. Install the extension from the Chrome Web Store inside the trading browser, then import
your wallet, or better, connect your Ledger.

**Why Debian?**
Stable, conservative, and one of the most audited Linux distributions in the world.

## 🙏 Credits

- [Debian](https://www.debian.org) and [live-build](https://salsa.debian.org/live-team/live-build)
- [KDE Plasma](https://kde.org/plasma-desktop/)
- [ScamSniffer scam-database](https://github.com/scamsniffer/scam-database) and
  [MetaMask eth-phishing-detect](https://github.com/MetaMask/eth-phishing-detect) for the phishing lists
- [Quad9](https://quad9.net) and [Cloudflare](https://one.one.one.one/family/) for malware-blocking DNS

## License

MIT. See [LICENSE](LICENSE). Phishing lists belong to their respective projects and keep their own licenses.

<sub>SolOS is an independent community project and is not affiliated with Solana Foundation, pump.fun, Phantom or any other project mentioned here.</sub>
