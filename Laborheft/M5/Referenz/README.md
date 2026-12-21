# Bildverarbeitung zum Stand 4ecfa8c

Drei unveränderte Referenzdateien aus dem [Roboterarm-Projekt](https://github.com/unger-robotics/roboterarm/tree/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf) erlauben die Offline-Bildtests nach Installation der Python-Pakete.

- [vision/calibration.py](https://github.com/unger-robotics/roboterarm/blob/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf/vision/calibration.py)
- [vision/peg_detector.py](https://github.com/unger-robotics/roboterarm/blob/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf/vision/peg_detector.py)
- [config/waveshare_4dof.yaml](https://github.com/unger-robotics/roboterarm/blob/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf/config/waveshare_4dof.yaml)

Die YAML dokumentiert den damaligen Stand. Sie enthält frühere Werte für die Kamerageometrie und für den konkreten damaligen Antrieb. Sie darf nicht ungeprüft auf einen umgebauten Arm übertragen werden. Der Laboraufruf Leerfeldtest.py ermittelt jedes Mal eine eigene Homografie. Stapeltest.py wertet Farben im Bildraum aus. Beide Skripte laden ausschließlich die Bildverarbeitung. Der Parameter `--repo` erlaubt alternativ den Vergleich mit einer eigenen Projektkopie.
