import scipy.signal as signal
import numpy as np
import preprocess
import matplotlib.pyplot as plt
import os

class MouseLFPAnalysis:
    def __init__(self, data, num_sessions, stim_onset, stim_offset, fs, cutoff):
        self.data = data
        self.samples_per_session = [data[i,0].shape[1] for i in range(4)]
        self.fs = fs
        self.cutoff = cutoff
        self.stim_onset = stim_onset
        self.stim_offset = stim_offset
        self.num_sessions = num_sessions
        self._filtered_tones = None
        
    @property
    def filtered_tones(self):
        if self._filtered_tones is None:
            print('Applying filtering...')
            self._filtered_tones = self._filtering()
        return self._filtered_tones
        
    def _filtering(self):
        nyq = self.fs / 2
        b, a = signal.butter(5, self.cutoff/nyq, btype='low')
        low_pass_data = []
        filtered_tones = [[] for _ in range(self.num_sessions)]
        tone_indices = [[] for _ in range(self.num_sessions)]
        self._mean_low = np.zeros((self.num_sessions,  max(self.samples_per_session)))
        self._mean_high = np.zeros((self.num_sessions, max(self.samples_per_session)))
        for sess in range(self.num_sessions):
            raw, idx = preprocess.median_absolute_deviation(self.data[sess, 0], self.stim_onset, self.stim_offset, k = 3)
            tones = self.data[sess, 4][idx].flatten()
            
            filtered = np.zeros_like(raw)
            for tr in range(raw.shape[0]):
                filtered[tr] = signal.filtfilt(b, a, raw[tr])
            low_pass_data.append(filtered)
            # Low / High tone 분리
            low_val, high_val = np.min(np.unique(tones)), np.max(np.unique(tones))
            idx_low  = np.where(tones == low_val)[0]
            idx_high = np.where(tones == high_val)[0]
            tone_indices[sess] = [idx_low, idx_high]
            
            low_trials  = filtered[idx_low]
            high_trials = filtered[idx_high]
            filtered_tones[sess] = [low_trials, high_trials]
        
        return filtered_tones
        
    
    def get_tone(self, sess, tone_type):
        if tone_type not in ['low', 'high']:
            raise ValueError("session_type must be 'low' or 'high'")
        else:
            if tone_type == 'low':
                tone_idx = 0
            else:
                tone_idx = 1
        
        if sess < 0 or sess >= self.num_sessions:
            raise ValueError(f"sess must be between 0 and {self.num_sessions - 1}")
        
        trials = self.filtered_tones[sess][tone_idx]
        
        return trials
    
    def get_mean_LFP(self, sess, tone_type):
        if tone_type not in ['low', 'high']:
            raise ValueError("session_type must be 'low' or 'high'")
        
        fig = plt.figure(figsize=(16, 10))
        fig.suptitle(f'Session {sess+1}', fontsize=16)
        time_ms = lambda samples: np.arange(samples) / self.fs * 1000

        trials = self.get_tone(sess, tone_type)
        mean_LFP = np.mean(trials, axis=0)
        sem = np.std(trials, axis=0) / np.sqrt(trials.shape[0])
        t = time_ms(trials.shape[1])
        
        return mean_LFP, sem, t
    
    def _plot_mean_LFP(self, sess, tone_type):
        mean_LFP, sem, t = self.get_mean_LFP(sess, tone_type)
        y_min, y_max = mean_LFP.min(), mean_LFP.max()
        plt.errorbar(t, mean_LFP[:len(t)], yerr=sem, fmt='none', ecolor='gray', alpha=0.5)
        plt.plot(t, mean_LFP[:len(t)], 'k', lw=2)
        plt.title(f'Mean LFP - {tone_type} Tone')
        plt.xlabel('Time (ms)')
        plt.ylabel('Amplitude (mV)')
        plt.ylim(y_min*1.1, y_max*1.1)
        plt.axvspan(100, 150, color='red', alpha=0.1, label='Stim')
        plt.legend()
    
    def plot_mean_LFP(self, sess, tone_type):
        self._plot_mean_LFP(sess, tone_type)
        
        plt.show()
        
    def _plot_spectrogram(self, sess, tone_type):
        trials = self.get_tone(sess, tone_type)
        mean_LFP = np.mean(trials, axis=0)
        window = signal.windows.hann(256)
        noverlap = 255

        Pxx, freqs, bins, im = plt.specgram(mean_LFP, 
                                            NFFT=256, Fs=self.fs, window=window, 
                                            noverlap=noverlap, cmap='jet')
        # plt.ylim(0, self.max_freq)
        plt.title(f'Spectrogram - {tone_type} Tone')
        plt.xlabel('Time (ms)')
        plt.ylabel('Frequency (Hz)')
        plt.colorbar(label='Intensity (dB)')
    
    def plot_spectrogram(self, sess, tone_type):
        self._plot_spectrogram(sess, tone_type)
        plt.show()
  
    
    def save_results(self, save_path):
        if os.path.isfile(save_path):
            raise ValueError("Path must be directory!")
        os.makedirs(save_path, exist_ok=True)
        import pickle
        with open(os.path.join(save_path, 'raw_tone.pkl'), 'wb') as f:
            pickle.dump(self.data, f)
        
        with open(os.path.join(save_path, 'filtered_tone.pkl'), 'wb') as f:
            pickle.dump(self.filtered_tones, f)
        
        print(f'Results saved to {save_path}')
        
    def save_plots(self, sess, tone_type, plot_type, save_path):
        if os.path.isfile(save_path):
            raise ValueError("Path must be directory!")
        os.makedirs(save_path, exist_ok=True)
        
        plt.figure()
        if plot_type == 'mean_LFP':
            self._plot_mean_LFP(sess, tone_type)
        elif plot_type == 'spectrogram':
            self._plot_spectrogram(sess, tone_type)
        else:
            raise ValueError("plot_type must be 'mean_LFP' or 'spectrogram'")
        
        save_file_path = os.path.join(save_path, f"sessen-{sess}_tone-{tone_type}_{plot_type}.png")
        plt.savefig(save_file_path)
        print(f'Plot saved to {save_file_path}')
