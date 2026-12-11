# LEVERAGE: CINDER CITY — iPhone Testing and iOS Build Investigation

## Status: ACTIVE INVESTIGATION (not permanently blocked)

---

## 1. Physical iPhone Testing Routes

### Route A: Xogot Connect (RECOMMENDED for Godot)
- **Service**: Xogot Connect — Remote Debugging for Godot on iPhone and iPad
- **URL**: https://blog.xogot.com/introducing-xogot-connect-remote-debugging-for-godot-on-iphone-and-ipad
- **How it works**: Bridges desktop Godot editor to Xogot on iOS, enabling run and debug on iPhone/iPad over Wi-Fi
- **Requirements**: Xogot app on iOS device, Godot editor on desktop
- **Status**: Available now, specifically designed for Godot
- **Covers**: Touch controls, safe-area layout, screen scaling, performance, audio, scene transitions

### Route B: SauceLab / BrowserStack App Live
- **Service**: SauceLab or BrowserStack App Live
- **URL**: https://www.browserstack.com/guide/aws-device-farm-alternatives
- **How it works**: Huge pool of real iOS devices for remote app testing
- **Requirements**: Export .ipa file, upload to service
- **Status**: Commercial service, requires subscription
- **Covers**: Touch, performance, device-specific issues, long-session stability

### Route C: AWS Device Farm
- **Service**: Amazon AWS Device Farm
- **URL**: https://aws.amazon.com/device-farm
- **How it works**: Test on real smartphones and tablets in AWS cloud
- **Requirements**: AWS account, .ipa upload
- **Status**: Available, pay-per-use
- **Covers**: Automated tests, manual testing, performance profiling

### Route D: Godot Remote (self-hosted)
- **Service**: Godot Remote module + mobile app
- **How it works**: Run Godot projects remotely on mobile devices
- **Requirements**: Personal iOS device
- **Status**: Open source, requires own device

### Route E: TestFlight (Apple)
- **Service**: Apple TestFlight
- **How it works**: Distribute beta builds to testers' real iPhones
- **Requirements**: Apple Developer Program ($99/year), Xcode build, approved testers
- **Status**: Apple's official beta testing platform
- **Covers**: Real device testing by external testers, worst-case scenarios

---

## 2. iOS Build Routes

### Route A: GitHub Actions + fastlane (RECOMMENDED — no Mac needed)
- **Method**: Use GitHub Actions with macOS runner + fastlane
- **URL**: https://www.reddit.com/r/godot/comments/1w03upj/fyi_you_can_build_for_ios_without_buying_a_mac
- **How it works**: GitHub Actions provides free macOS runners. Use fastlane to automate the Xcode build process. Only need a Mac once to set up Xcode Cloud, then never need one again.
- **Requirements**: GitHub repository (already have), Apple Developer cert, provisioning profile
- **Status**: Proven workflow, community-documented for Godot
- **Cost**: Free GitHub Actions minutes (2000/month for free tier)

### Route B: ShipThis
- **Service**: ShipThis — Godot iOS export without a Mac
- **URL**: https://shipth.is/docs/guides/godot-ios-without-a-mac
- **How it works**: Cloud-based iOS build service for Godot
- **Status**: Commercial, specifically for Godot

### Route C: MacInCloud
- **Service**: Rent remote macOS instances
- **URL**: https://www.macincloud.com
- **How it works**: Full macOS desktop in the cloud, install Godot + Xcode
- **Requirements**: MacInCloud subscription, Apple Developer cert
- **Status**: Available, proven for Godot iOS exports
- **Cost**: ~$20-50/month

### Route D: Xcode Cloud (Apple native)
- **Service**: Apple Xcode Cloud
- **URL**: https://developer.apple.com/xcode-cloud
- **How it works**: Apple's native CI/CD for iOS builds
- **Requirements**: Apple Developer Program, Xcode project
- **Status**: Available, 25 free builds/month with Apple Developer Program

---

## 3. Action Plan

### Immediate (Run 63 preparation)
1. **Set up GitHub Actions macOS build** using the fastlane approach
2. **Obtain Apple Developer Program membership** ($99/year)
3. **Create signing certificates and provisioning profiles**
4. **Configure Godot iOS export preset**
5. **Test .ipa build via GitHub Actions**

### For physical device testing (Run 63)
1. **Use Xogot Connect** for rapid Godot-native debugging on iPhone
2. **Use TestFlight** for broader beta testing on iPhone 16 and iPhone 13 mini
3. **Use BrowserStack/SauceLab** for device farm coverage if needed

### Worst-case scenario testing
- Rain/night conditions: TestFlight on real devices
- Traffic/crowd/combat: Xogot Connect for live debugging
- Long-session stability: TestFlight with extended play sessions
- Thermal behavior: Real device profiling via Xcode Instruments

---

## 4. Current Blocker Status

| Requirement | Status | Resolution Path | ETA |
|-------------|--------|-----------------|-----|
| iOS .ipa build | BLOCKED | GitHub Actions macOS runner + fastlane | Can set up now |
| Physical iPhone 16 test | BLOCKED | Xogot Connect or TestFlight | Requires Apple Dev account |
| Physical iPhone 13 mini test | BLOCKED | Xogot Connect or TestFlight | Requires Apple Dev account |
| Xcode Cloud setup | BLOCKED | One-time Mac access for initial config | Borrow/rent Mac once |

**These are NOT permanent blockers.** The technology and services exist. The resolution requires:
1. Apple Developer Program enrollment ($99/year)
2. GitHub Actions configuration (free)
3. One-time Mac access for certificate setup (can rent via MacInCloud ~$20)

---

## 5. Desktop Validation (available now)

Until physical device testing is established, the following desktop validation methods provide the strongest available evidence:

- **Xvfb + llvmpipe GL**: Headless graphical rendering with real GL compatibility renderer (already in use)
- **Godot GL Compatibility mode**: Matches mobile renderer behavior
- **Multiple resolutions**: 1280x720 (16:9), 2340x1080 (iPhone 16 portrait), 1080x2340 (landscape)
- **OCR verification**: Text readability confirmed via Tesseract
- **VLM verification**: Visual quality confirmed via Z.AI vision model
- **Automated tests**: 14/14 M01 PASS, 12/12 menu PASS, 39/39 architecture PASS

These do NOT replace physical device testing but provide strong evidence for non-device-specific requirements.
