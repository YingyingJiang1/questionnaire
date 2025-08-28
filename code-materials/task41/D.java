
@Override
public void onBroadcastReceived(final Intent intent) {
    super.onBroadcastReceived(intent);
    final String action = intent.getAction();
    if (Intent.ACTION_CONFIGURATION_CHANGED.equals(action)) {
        closeItemsList();
    } else if (ACTION_PLAY_PAUSE.equals(action)) {
        if (!fragmentIsVisible) {
            onFragmentStopped();
        }
    } else if (VideoDetailFragment.ACTION_VIDEO_FRAGMENT_STOPPED.equals(action)) {
        fragmentIsVisible = false;
        onFragmentStopped();
    } else if (VideoDetailFragment.ACTION_VIDEO_FRAGMENT_RESUMED.equals(action)) {
        fragmentIsVisible = true;
        player.useVideoSource(true);
        if (!isControlsVisible()) {
            hideSystemUIIfNeeded();
        }
    }
}
