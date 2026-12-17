# LFP band power (band-pass + log Hilbert envelope)

Use for LFP regime / band-power questions on `bwm_lfp` (250 Hz) data.

## Bands (Hz)
| band  | range  |
|-------|--------|
| delta | 1-4    |
| theta | 4-8    |
| alpha | 8-12   |
| beta  | 12-30  |
| gamma | 30-100 |

On lfpack data, upper edge should be capped at 90 Hz, below the 100 Hz compression `fmax` and the 125 Hz Nyquist.

### Not the ephys-atlas bands
`ibleatools` (`ephysatlas.features.BANDS`, `lf()`) defines different bands for static per-channel atlas features: delta 0-4, theta 4-10, alpha 8-12 (overlaps theta), beta 15-30, gamma 30-90, lfp 0-90 Hz. Its `psd_<band>` values are one number per channel: a periodogram over the whole snippet, cosine-weighted band average, in dB; `psd_residual_<band>` is the same relative to a specparam 1/f fit. This note's envelope is a time series. Do not compare values across the two definitions; state which one an analysis uses.

## Method
1. Zero-phase band-pass: 4th-order Butterworth, `sosfiltfilt`, per channel.
2. Envelope: `abs(hilbert(filtered))` (analytic amplitude).
3. `log` of the envelope, floored at `median * 1e-6` to avoid `-inf` on silent samples.
4. Filter and Hilbert over the **whole trace** (or a window padded by several seconds, >= 6 s for delta), never per short chunk: both have non-compact support and give edge artefacts.
5. Mask or exclude `sr.saturation_times()` stretches; the filters spread saturation into neighbouring samples, so pad the exclusion.

```python
from scipy.signal import butter, hilbert, sosfiltfilt
sos = butter(4, band, btype="band", fs=sr.fs, output="sos")
env = np.abs(hilbert(sosfiltfilt(sos, volts, axis=0), axis=0))   # volts: (n_samples, n_ch)
log_env = np.log(np.maximum(env, np.median(env, axis=0, keepdims=True) * 1e-6))
```

## Reading
`LFPackReader(h5, recording=pid, bin_channels=8)` sums 8 adjacent channels (384 -> 48) at read time; adjacent raw channels are near-duplicates. Region labels are in `sr.channels["acronym"]`.
Match VISp with `^VISp(\d|$)`: a `startswith("VISp")` also catches VISpm/VISpl/VISpor.
