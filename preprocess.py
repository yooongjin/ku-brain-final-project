import numpy as np
import matplotlib.pyplot as plt

def median_absolute_deviation(data, stim_onset, stim_offset, k = 6):
    raw0 = data            # (n_trials, n_samples)
    n_trials = raw0.shape[0]

    def mad(x):
        return np.median(np.abs(x - np.median(x)))

    # 통계량 계산
    p2p = raw0.max(axis=1) - raw0.min(axis=1)
    pre_std = raw0[:, :stim_onset].std(axis=1)
    baseline_mean = raw0[:, :stim_onset].mean(axis=1)

    # 강건한 임계값 (median + k*MAD)
    
    p2p_thr = np.median(p2p) + k * mad(p2p)
    prestd_thr = np.median(pre_std) + k * mad(pre_std)
    base_thr = np.median(baseline_mean) + k * mad(baseline_mean)

    # outlier 인덱스
    outlier_mask = (p2p > p2p_thr) | (pre_std > prestd_thr) | (np.abs(baseline_mean - np.median(baseline_mean)) > base_thr)
    outlier_idx = np.where(outlier_mask)[0]
    good_idx = np.where(~outlier_mask)[0]

    print(f"Before rejection: {n_trials} trials")
    print(f"Detected outliers: {len(outlier_idx)} trials")
    print(f"After rejection: {len(good_idx)} trials")
    print("Outlier indices (example up to 50):", outlier_idx[:50])

    # 정상 시도만 선택
    clean_trials = raw0[good_idx]

    # 플롯: 정상 시도 평균 vs outlier 몇개 예시
    plt.figure(figsize=(8,4))
    plt.plot(np.mean(clean_trials, axis=0), color='C0', label='mean of clean trials')
    for i, idx in enumerate(outlier_idx[:5]):
        plt.plot(raw0[idx], color='C1', alpha=0.7, label='outlier' if i==0 else None)
    plt.axvspan(stim_onset, stim_offset, color='gray', alpha=0.2, label='stimulus window')
    plt.legend()
    plt.title('Clean mean (blue) and first few outliers (red)')
    plt.show()
    
    return clean_trials, outlier_idx