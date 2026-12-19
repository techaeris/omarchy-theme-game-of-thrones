// Game of Thrones — Ice & Fire Edition — Centered Astrolabe Plaque Lockscreen
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Features a centered North Frost (#f2f4f8) clock framed by ornate Crown Gold
// (#d9a441) astrolabe rings, forged-steel clasps, and Ice-to-Fire rules on
// Deep Blood-Crimson Charcoal (#160d0e).
// Edit here or with:
//   omarchy-shell lock editDesign my-westeroscenter
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 2

  // Game of Thrones — Ice & Fire Edition Palette
  readonly property color bloodCharcoal: "#160d0e"
  readonly property color obsidianGlass: "#0e090a"
  readonly property color lannisterSelection: "#3a1a1f"
  readonly property color forgedAshSteel: "#2d2224"
  readonly property color cardSurface: Qt.rgba(22 / 255, 13 / 255, 14 / 255, 0.91)
  readonly property color inputFill: Qt.rgba(14 / 255, 9 / 255, 10 / 255, 0.95)
  readonly property color softShadow: Qt.rgba(6 / 255, 3 / 255, 4 / 255, 0.74)
  readonly property color weatheredSteel: "#d4d8e0"
  readonly property color northFrost: "#f2f4f8"
  readonly property color castleStone: "#7e7378"
  readonly property color crownGold: "#d9a441"
  readonly property color brightGold: "#f0be59"
  readonly property color glacialBlue: "#6ca8e6"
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

  // 1. Active Game of Thrones wallpaper with deep crimson-obsidian vignette
  Wallpaper {
    anchors.fill: parent
    lock: lock
    blur: 0.06
    dim: 0.18
    contrast: 0.04
    vignette: true
    vignetteTop: 0.28
    vignetteMiddle: 0.05
    vignetteBottom: 0.36
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Centered Westeros Astrolabe Clock Plaque on Deep Blood-Crimson Charcoal (#160d0e)
  Rectangle {
    id: centerPlaque
    visible: !lock.hideTime
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.bottom: authStack.top
    anchors.bottomMargin: Math.round(Math.max(36, Math.min(72, lock.height * 0.056)))
    width: Math.max(clockCol.implicitWidth + 188, 636)
    height: clockCol.implicitHeight + 104
    radius: 2
    color: lock.cardSurface
    border.width: 2
    border.color: lock.withAlpha(lock.castleStone, 0.72)
    clip: true

    layer.enabled: true
    layer.effect: MultiEffect {
      shadowEnabled: true
      shadowColor: lock.softShadow
      shadowBlur: 0.82
      shadowVerticalOffset: 12
    }

    // Inner antique Crown Gold double molding
    Rectangle {
      anchors.fill: parent
      anchors.margins: 8
      radius: 1
      color: "transparent"
      border.width: 1
      border.color: lock.withAlpha(lock.crownGold, 0.72)
    }

    // Ornate Crown Gold astrolabe rings & forged-steel heraldic corner brackets
    Canvas {
      id: astrolabeBackdrop
      anchors.fill: parent
      onPaint: {
        var ctx = getContext("2d")
        ctx.clearRect(0, 0, width, height)
        var cx = width / 2
        var cy = height / 2

        // Concentric ornate Crown Gold astrolabe rings behind the clock
        ctx.save()
        ctx.strokeStyle = "rgba(217,164,65,0.18)"
        ctx.lineWidth = 1.4
        ctx.beginPath()
        ctx.arc(cx, cy, Math.min(width, height) * 0.44, 0, Math.PI * 2)
        ctx.stroke()

        ctx.strokeStyle = "rgba(217,164,65,0.28)"
        ctx.setLineDash([6, 8])
        ctx.beginPath()
        ctx.arc(cx, cy, Math.min(width, height) * 0.37, 0, Math.PI * 2)
        ctx.stroke()
        ctx.setLineDash([])

        // Subtle Ice (left) and Fire (right) astrolabe outer arcs
        ctx.strokeStyle = "rgba(108,168,230,0.34)"
        ctx.lineWidth = 2.0
        ctx.beginPath()
        ctx.arc(cx, cy, Math.min(width, height) * 0.47, Math.PI * 0.72, Math.PI * 1.28)
        ctx.stroke()

        ctx.strokeStyle = "rgba(201,59,59,0.34)"
        ctx.beginPath()
        ctx.arc(cx, cy, Math.min(width, height) * 0.47, -Math.PI * 0.28, Math.PI * 0.28)
        ctx.stroke()
        ctx.restore()

        // Ornate forged-steel & Crown Gold corner brackets with heraldic studs
        var pad = 14
        var arm = 32
        ctx.lineWidth = 2.0
        ctx.lineCap = "square"

        // Top-left & Top-right: Crown Gold (#d9a441)
        ctx.strokeStyle = "#d9a441"
        ctx.beginPath()
        ctx.moveTo(pad, pad + arm); ctx.lineTo(pad, pad); ctx.lineTo(pad + arm, pad)
        ctx.moveTo(width - pad - arm, pad); ctx.lineTo(width - pad, pad); ctx.lineTo(width - pad, pad + arm)
        ctx.stroke()

        // Bottom-left: Glacial Blue (#6ca8e6)  |  Bottom-right: Dragonfire Crimson (#c93b3b)
        ctx.strokeStyle = "#6ca8e6"
        ctx.beginPath()
        ctx.moveTo(pad, height - pad - arm); ctx.lineTo(pad, height - pad); ctx.lineTo(pad + arm, height - pad)
        ctx.stroke()

        ctx.strokeStyle = "#c93b3b"
        ctx.beginPath()
        ctx.moveTo(width - pad - arm, height - pad); ctx.lineTo(width - pad, height - pad); ctx.lineTo(width - pad, height - pad - arm)
        ctx.stroke()

        // Antique gold rivets in each corner
        ctx.fillStyle = "#f0be59"
        var pts = [
          [pad + 7, pad + 7],
          [width - pad - 7, pad + 7],
          [pad + 7, height - pad - 7],
          [width - pad - 7, height - pad - 7]
        ]
        for (var i = 0; i < pts.length; i++) {
          ctx.beginPath()
          ctx.arc(pts[i][0], pts[i][1], 2.2, 0, Math.PI * 2)
          ctx.fill()
        }
      }
      onWidthChanged: requestPaint()
      onHeightChanged: requestPaint()
    }

    Column {
      id: clockCol
      anchors.centerIn: parent
      spacing: 10

      // Westeros heraldic eyebrow
      Row {
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 14

        Rectangle {
          width: 36; height: 1
          anchors.verticalCenter: parent.verticalCenter
          color: lock.withAlpha(lock.glacialBlue, 0.85)
        }

        Text {
          text: "GAME OF THRONES  •  ICE & FIRE"
          textFormat: Text.PlainText
          color: lock.crownGold
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.82)
          font.weight: Font.Bold
          font.letterSpacing: 3.4
        }

        Rectangle {
          width: 36; height: 1
          anchors.verticalCenter: parent.verticalCenter
          color: lock.withAlpha(lock.dragonfireRed, 0.85)
        }
      }

      // Centered North Frost (#f2f4f8) Serif Clock with Crown Gold Colon
      Row {
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 8

        Text {
          text: lock.clock("HH")
          textFormat: Text.PlainText
          color: lock.northFrost
          font.family: lock.serifFont
          font.pixelSize: Math.round(Style.font.baseSize * 8.2)
          font.weight: Font.Normal
          font.letterSpacing: 6
        }

        Text {
          text: ":"
          textFormat: Text.PlainText
          color: lock.crownGold
          font.family: lock.serifFont
          font.pixelSize: Math.round(Style.font.baseSize * 7.2)
          font.weight: Font.Normal
          anchors.verticalCenter: parent.verticalCenter
          anchors.verticalCenterOffset: -6
        }

        Text {
          text: lock.clock("mm")
          textFormat: Text.PlainText
          color: lock.northFrost
          font.family: lock.serifFont
          font.pixelSize: Math.round(Style.font.baseSize * 8.2)
          font.weight: Font.Normal
          font.letterSpacing: 6
        }
      }

      // Ornate Ice-to-Fire astrolabe rule with Crown Gold diamond medallion
      Canvas {
        anchors.horizontalCenter: parent.horizontalCenter
        width: 400
        height: 30
        onPaint: {
          var ctx = getContext("2d")
          ctx.clearRect(0, 0, width, height)
          var cy = height / 2
          var cx = width / 2

          // Left Ice gradient rule
          var gL = ctx.createLinearGradient(8, 0, cx - 24, 0)
          gL.addColorStop(0, "rgba(108,168,230,0.0)")
          gL.addColorStop(0.55, "rgba(108,168,230,0.85)")
          gL.addColorStop(1, "rgba(217,164,65,0.95)")
          ctx.fillStyle = gL
          ctx.fillRect(8, cy - 1, cx - 32, 1.8)

          // Right Fire gradient rule
          var gR = ctx.createLinearGradient(cx + 24, 0, width - 8, 0)
          gR.addColorStop(0, "rgba(217,164,65,0.95)")
          gR.addColorStop(0.45, "rgba(201,59,59,0.85)")
          gR.addColorStop(1, "rgba(201,59,59,0.0)")
          ctx.fillStyle = gR
          ctx.fillRect(cx + 24, cy - 1, cx - 32, 1.8)

          // Central Crown Gold astrolabe medallion
          ctx.beginPath()
          ctx.arc(cx, cy, 10.5, 0, Math.PI * 2)
          ctx.fillStyle = "#0e090a"
          ctx.fill()
          ctx.strokeStyle = "#d9a441"
          ctx.lineWidth = 1.5
          ctx.stroke()

          ctx.beginPath()
          ctx.moveTo(cx, cy - 5.2)
          ctx.lineTo(cx + 5.2, cy)
          ctx.lineTo(cx, cy + 5.2)
          ctx.lineTo(cx - 5.2, cy)
          ctx.closePath()
          ctx.fillStyle = "#f0be59"
          ctx.fill()
        }
      }

      // Date readout
      Text {
        anchors.horizontalCenter: parent.horizontalCenter
        topPadding: 2
        text: (lock.date("dddd") + "  •  " + lock.date("MMMM d, yyyy")).toUpperCase()
        textFormat: Text.PlainText
        color: lock.weatheredSteel
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.96)
        font.weight: Font.Medium
        font.letterSpacing: 2.8
      }

      // Live weather readout
      Text {
        visible: lock.weatherDisplay.length > 0
        anchors.horizontalCenter: parent.horizontalCenter
        topPadding: 2
        text: lock.weatherDisplay
        textFormat: Text.PlainText
        color: lock.glacialBlue
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.88)
        font.weight: Font.Medium
        font.letterSpacing: 2.2
      }
    }
  }

  // 3. Centered Obsidian Dragonglass Password Field & Status Banner
  Column {
    id: authStack
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.verticalCenter: parent.verticalCenter
    anchors.verticalCenterOffset: Math.round(lock.height * 0.17)
    spacing: 14

    PasswordField {
      id: field
      lock: lock
      anchors.horizontalCenter: parent.horizontalCenter
      width: 382
      height: 50
      radius: 2
      outlineThickness: 1
      showLockGlyph: false
      shakeOnFail: true
      textAlignment: TextInput.AlignHCenter
      placeholder: lock.tr("SPEAK THE WORD")
      color: lock.inputFill
      textColor: lock.northFrost
      mutedColor: lock.castleStone
      accentColor: lock.crownGold
      errorColor: lock.brightDragonfire
      outlineColor: lock.activeInput ? lock.brightGold : lock.withAlpha(lock.crownGold, 0.56)
      outlineErrorColor: lock.dragonfireRed
    }

    Binding {
      target: field.input
      property: "color"
      value: field.revealed ? lock.northFrost : lock.weatheredSteel
    }

    Rectangle {
      anchors.horizontalCenter: parent.horizontalCenter
      opacity: lock.snapshotMode ? 0 : 1
      width: statusText.implicitWidth + 34
      height: 28
      radius: 2
      color: lock.cardSurface
      border.width: 1
      border.color: lock.failedAttempts > 0 ? lock.dragonfireRed : lock.withAlpha(lock.crownGold, 0.55)

      Text {
        id: statusText
        anchors.centerIn: parent
        text: lock.failedAttempts > 0
          ? lock.tr(lock.failedAttempts === 1 ? "1 GATE DENIED" : "%1 GATES DENIED").arg(lock.failedAttempts)
          : (lock.userName.toUpperCase() + "  //  WESTEROS ASTROLABE  •  PRESS ENTER")
        textFormat: Text.PlainText
        color: lock.failedAttempts > 0 ? lock.brightDragonfire : lock.weatheredSteel
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.80)
        font.weight: Font.Medium
        font.letterSpacing: 2.2
      }
    }
  }
}
