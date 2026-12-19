// Game of Thrones — Ice & Fire Edition — Asymmetric Left-Rail House Banner HUD
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Anchored bottom-left as a Night's Watch / Great House banner HUD accented in
// Glacial Wall Blue (#6ca8e6), Crown Gold (#d9a441), and Dragonfire Crimson (#c93b3b)
// on Deep Blood-Crimson Charcoal (#160d0e).
// Edit here or with:
//   omarchy-shell lock editDesign my-westerosside
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 2

  readonly property int marginX: Math.round(Math.max(48, width * 0.052))
  readonly property int marginY: Math.round(Math.max(44, height * 0.062))
  readonly property int panelWidth: Math.min(476, Math.round(width * 0.35))

  // Game of Thrones — Ice & Fire Edition Palette
  readonly property color bloodCharcoal: "#160d0e"
  readonly property color obsidianGlass: "#0e090a"
  readonly property color lannisterSelection: "#3a1a1f"
  readonly property color forgedAshSteel: "#2d2224"
  readonly property color hudPanel: Qt.rgba(22 / 255, 13 / 255, 14 / 255, 0.92)
  readonly property color shadowStrip: Qt.rgba(14 / 255, 9 / 255, 10 / 255, 0.96)
  readonly property color softShadow: Qt.rgba(6 / 255, 3 / 255, 4 / 255, 0.72)
  readonly property color weatheredSteel: "#d4d8e0"
  readonly property color northFrost: "#f2f4f8"
  readonly property color castleStone: "#7e7378"
  readonly property color crownGold: "#d9a441"
  readonly property color brightGold: "#f0be59"
  readonly property color glacialBlue: "#6ca8e6"
  readonly property color iceCyan: "#6ec4d6"
  readonly property color dragonfireRed: "#c93b3b"
  readonly property color brightDragonfire: "#e85656"

  readonly property string serifFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["Garamond", "Cinzel", "Baskerville Old Face", "Georgia", "Liberation Serif"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "serif"
  }

  readonly property string monoFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["JetBrainsMono Nerd Font", "Adwaita Mono", "Liberation Mono", "DejaVu Sans Mono"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "monospace"
  }

  property bool useImperial: true

  function parseWeatherUnit(jsonText) {
    try {
      var cfg = JSON.parse(jsonText)
      if (cfg && Array.isArray(cfg.plugins)) {
        for (var i = 0; i < cfg.plugins.length; i++) {
          var p = cfg.plugins[i]
          if (p && p.id === "io.github.sirjul1337.lock-explorer" && typeof p.weatherUnit === "string") {
            var pu = p.weatherUnit.toLowerCase()
            if (pu === "metric" || pu === "c") return false
            if (pu === "imperial" || pu === "f") return true
          }
        }
      }
      var layout = cfg && cfg.bar && cfg.bar.layout
      if (layout && typeof layout === "object") {
        var zones = Object.keys(layout)
        for (var z = 0; z < zones.length; z++) {
          var list = layout[zones[z]]
          if (!Array.isArray(list)) continue
          for (var j = 0; j < list.length; j++) {
            var entry = list[j]
            if (entry && entry.id === "omarchy.weather" && typeof entry.unit === "string") {
              var u = entry.unit.toLowerCase()
              if (u === "metric") return false
              if (u === "imperial") return true
            }
          }
        }
      }
    } catch (e) {}
    return true
  }

  CappedFile {
    path: Quickshell.env("HOME") + "/.config/omarchy/shell.json"
    maxBytes: 65536
    onLoaded: lock.useImperial = lock.parseWeatherUnit(text())
  }

  LiveWeather {
    id: weather
    lock: lock
  }

  readonly property string weatherTemp: weather.current
    ? (lock.useImperial ? weather.current.temp_F + "°F" : weather.current.temp_C + "°C")
    : ""
  readonly property string weatherDisplay: weatherTemp.length > 0
    ? (weather.condition.length > 0 ? weatherTemp + "  •  " + weather.condition.toUpperCase() : weatherTemp)
    : ""

  readonly property bool activeInput: lock.authenticatingPassword || lock.passwordText.length > 0

  // 1. Crisp Game of Thrones wallpaper backdrop
  Wallpaper {
    anchors.fill: parent
    lock: lock
    blur: 0.03
    dim: 0.12
    contrast: 0.04
    vignette: true
    vignetteTop: 0.18
    vignetteMiddle: 0.0
    vignetteBottom: 0.30
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Top-Left Night's Watch / House Banner Status Placard
  Rectangle {
    anchors.left: parent.left
    anchors.top: parent.top
    anchors.leftMargin: lock.marginX
    anchors.topMargin: Math.round(lock.marginY * 0.78)
    opacity: lock.snapshotMode ? 0 : 1
    width: topBadgeRow.implicitWidth + 32
    height: 34
    radius: 2
    color: lock.hudPanel
    border.width: 1
    border.color: lock.withAlpha(lock.crownGold, 0.55)

    // Dual Ice & Fire banner edge strip
    Rectangle {
      anchors.left: parent.left
      anchors.top: parent.top
      height: parent.height / 2
      width: 3
      color: lock.glacialBlue
    }
    Rectangle {
      anchors.left: parent.left
      anchors.bottom: parent.bottom
      height: parent.height / 2
      width: 3
      color: lock.dragonfireRed
    }

    Row {
      id: topBadgeRow
      anchors.centerIn: parent
      anchors.horizontalCenterOffset: 2
      spacing: 10

      Text {
        text: "◈"
        textFormat: Text.PlainText
        color: lock.crownGold
        font.family: lock.monoFont
        font.pixelSize: Style.font.subtitle
        anchors.verticalCenter: parent.verticalCenter
      }

      Text {
        text: lock.fingerprintConfigured
          ? lock.fingerprintHint(lock.tr("WATCH READY")).toUpperCase()
          : "NIGHT'S WATCH  //  ICE & FIRE HUD"
        textFormat: Text.PlainText
        color: lock.northFrost
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.82)
        font.weight: Font.Medium
        font.letterSpacing: 2.4
        anchors.verticalCenter: parent.verticalCenter
      }
    }
  }

  // 3. Asymmetric Bottom-Left House-Banner HUD Column
  Rectangle {
    id: hudBlock
    anchors.left: parent.left
    anchors.bottom: parent.bottom
    anchors.leftMargin: lock.marginX
    anchors.bottomMargin: lock.marginY
    width: lock.panelWidth
    height: blockCol.implicitHeight + 58
    radius: 2
    color: lock.hudPanel
    border.width: 1
    border.color: lock.withAlpha(lock.castleStone, 0.65)

    layer.enabled: true
    layer.effect: MultiEffect {
      shadowEnabled: true
      shadowColor: lock.softShadow
      shadowBlur: 0.76
      shadowVerticalOffset: 10
    }

    // Left vertical Ice-to-Fire House-banner spine
    Rectangle {
      anchors.left: parent.left
      anchors.top: parent.top
      anchors.bottom: parent.bottom
      anchors.margins: 6
      width: 3
      gradient: Gradient {
        GradientStop { position: 0.0; color: lock.glacialBlue }
        GradientStop { position: 0.5; color: lock.crownGold }
        GradientStop { position: 1.0; color: lock.dragonfireRed }
      }
    }

    // Inner antique Crown Gold hairline frame
    Rectangle {
      anchors.fill: parent
      anchors.margins: 6
      color: "transparent"
      border.width: 1
      border.color: lock.withAlpha(lock.crownGold, 0.48)
    }

    // Corner house pips on right edge (Glacial Blue top, Dragonfire Crimson bottom)
    Rectangle { x: parent.width - 15; y: 11; width: 5; height: 5; color: lock.glacialBlue }
    Rectangle { x: parent.width - 15; y: parent.height - 16; width: 5; height: 5; color: lock.dragonfireRed }

    Column {
      id: blockCol
      anchors.left: parent.left
      anchors.right: parent.right
      anchors.verticalCenter: parent.verticalCenter
      anchors.leftMargin: 30
      anchors.rightMargin: 24
      spacing: 12

      // Eyebrow row
      Row {
        visible: !lock.hideTime
        width: parent.width
        spacing: 10

        Rectangle {
          width: 18
          height: 2
          anchors.verticalCenter: parent.verticalCenter
          color: lock.glacialBlue
        }

        Text {
          text: "CASTLE BLACK"
          textFormat: Text.PlainText
          color: lock.crownGold
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.78)
          font.weight: Font.Bold
          font.letterSpacing: 2.6
        }

        Text {
          text: "//  SEVEN KINGDOMS"
          textFormat: Text.PlainText
          color: lock.dragonfireRed
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.78)
          font.weight: Font.Bold
          font.letterSpacing: 2.0
        }
      }

      // Serif Clock (HH:mm) in North Frost
      Text {
        visible: !lock.hideTime
        width: parent.width
        text: lock.clock("HH:mm")
        textFormat: Text.PlainText
        color: lock.northFrost
        font.family: lock.serifFont
        font.pixelSize: Math.round(Style.font.baseSize * 6.2)
        font.weight: Font.Normal
        font.letterSpacing: 5
        minimumPixelSize: 30
        fontSizeMode: Text.HorizontalFit
        lineHeight: 0.92
      }

      // Great Houses Banner Spec Strip (Obsidian Dragonglass + House swatches)
      Rectangle {
        visible: !lock.hideTime
        width: parent.width
        height: 28
        color: lock.shadowStrip
        border.width: 1
        border.color: lock.forgedAshSteel

        Row {
          anchors.left: parent.left
          anchors.leftMargin: 10
          anchors.verticalCenter: parent.verticalCenter
          spacing: 5

          Rectangle { width: 3; height: 13; color: lock.glacialBlue }
          Rectangle { width: 3; height: 13; color: lock.crownGold }
          Rectangle { width: 3; height: 13; color: lock.dragonfireRed }

          Item { width: 4; height: 1 }

          Text {
            text: "WESTEROS // #160D0E"
            textFormat: Text.PlainText
            color: lock.weatheredSteel
            font.family: lock.monoFont
            font.pixelSize: Math.round(Style.font.baseSize * 0.72)
            font.weight: Font.Medium
            font.letterSpacing: 1.8
            anchors.verticalCenter: parent.verticalCenter
          }
        }

        Row {
          anchors.right: parent.right
          anchors.rightMargin: 10
          anchors.verticalCenter: parent.verticalCenter
          spacing: 6

          Text {
            text: "ICE ◈ FIRE"
            textFormat: Text.PlainText
            color: lock.crownGold
            font.family: lock.monoFont
            font.pixelSize: Math.round(Style.font.baseSize * 0.72)
            font.weight: Font.Bold
            anchors.verticalCenter: parent.verticalCenter
          }

          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.glacialBlue }
          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.weatheredSteel }
          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.crownGold }
          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.dragonfireRed }
        }
      }

      // Date + live weather column
      Column {
        visible: !lock.hideTime
        spacing: 3

        Text {
          text: (lock.date("dddd") + "  //  " + lock.date("d MMM yyyy")).toUpperCase()
          textFormat: Text.PlainText
          color: lock.weatheredSteel
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.92)
          font.weight: Font.Medium
          font.letterSpacing: 2.2
        }

        Text {
          visible: lock.weatherDisplay.length > 0
          text: lock.weatherDisplay
          textFormat: Text.PlainText
          color: lock.glacialBlue
          font.family: lock.monoFont
          font.pixelSize: Style.font.bodySmall
          font.weight: Font.Medium
          font.letterSpacing: 1.8
        }
      }

      // Obsidian Dragonglass password field
      PasswordField {
        id: field
        lock: lock
        width: parent.width
        height: 46
        radius: 2
        outlineThickness: 1
        showLockGlyph: true
        shakeOnFail: true
        textAlignment: TextInput.AlignLeft
        placeholder: lock.tr("PASSCODE")
        color: lock.shadowStrip
        textColor: lock.northFrost
        mutedColor: lock.castleStone
        accentColor: lock.crownGold
        errorColor: lock.brightDragonfire
        outlineColor: lock.activeInput ? lock.glacialBlue : lock.withAlpha(lock.crownGold, 0.52)
        outlineErrorColor: lock.dragonfireRed
      }

      Binding {
        target: field.input
        property: "color"
        value: field.revealed ? lock.northFrost : lock.weatheredSteel
      }

      // Footer status row
      Row {
        width: parent.width
        spacing: 8
        opacity: lock.snapshotMode ? 0 : 1

        Rectangle {
          width: 14
          height: 2
          anchors.verticalCenter: parent.verticalCenter
          color: lock.failedAttempts > 0 ? lock.dragonfireRed : lock.crownGold
        }

        Text {
          text: lock.failedAttempts > 0
            ? lock.tr(lock.failedAttempts === 1 ? "1 GATE DENIED" : "%1 GATES DENIED").arg(lock.failedAttempts)
            : (lock.userName.toUpperCase() + "  •  WATCH STANDS READY")
          textFormat: Text.PlainText
          color: lock.failedAttempts > 0 ? lock.brightDragonfire : lock.weatheredSteel
          font.family: lock.monoFont
          font.pixelSize: Style.font.bodySmall
          font.weight: Font.Medium
          font.letterSpacing: 1.8
        }
      }
    }
  }
}
