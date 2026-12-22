import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation {
    id: presentation
    Timer {
        interval: 20000
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }
    Slide {
        Image {
            source: "nova-mark.png"
            width: 160
            height: 160
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 30
            width: 600
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
            text: qsTr("Welcome to Nova Desktop 1.2.<br/>The installer will copy Nova to your chosen drive and set up its bootloader.")
        }
    }
}
