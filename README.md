# Field Notes Calculator

A calculator with a native Python desktop app and a responsive browser frontend.
Both support addition, subtraction, multiplication, division, decimals, percent,
sign toggle, keyboard input, and calculation history.

## Desktop app

```bash
python calculator.py
```

Tkinter is included with most standard Python installations. On Linux, install
the distribution's Tk package if the `tkinter` module is unavailable.

## Browser frontend

Open `web/index.html` in a browser. The browser calculator runs locally and
stores recent calculations in the browser's local storage.