<script lang="ts">
  import { onMount } from 'svelte';

  let voices = $state<string[]>([]);
  let selectedVoice = $state<string>('');
  let text = $state<string>('');
  let isGenerating = $state<boolean>(false);
  let audioUrl = $state<string | null>(null);
  let currentAudio = $state<HTMLAudioElement | null>(null);
  let errorMessage = $state<string>('');

  $effect(() => {
    // This runs on mount
    fetch('http://localhost:8000/voices')
      .then(res => res.json())
      .then(data => {
        voices = data.voices;
        if (voices.length > 0) {
          selectedVoice = voices[1] || voices[0];
        }
      })
      .catch(err => {
        errorMessage = 'Failed to load voices from backend (is it running?): ' + err.message;
      });
  });

  async function generateAndPlay() {
    if (!text.trim()) {
      errorMessage = 'Please enter some text.';
      return;
    }
    
    errorMessage = '';
    isGenerating = true;
    
    try {
      if (currentAudio) {
        currentAudio.pause();
        currentAudio.currentTime = 0;
      }
      if (audioUrl) {
        URL.revokeObjectURL(audioUrl);
      }
      
      const response = await fetch('http://localhost:8000/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, voice: selectedVoice })
      });
      
      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || 'Generation failed');
      }
      
      const blob = await response.blob();
      audioUrl = URL.createObjectURL(blob);
      currentAudio = new Audio(audioUrl);
      currentAudio.play();
    } catch (err: any) {
      errorMessage = err.message;
    } finally {
      isGenerating = false;
    }
  }
</script>

<main class="container">
  <div class="glass-panel">
    <h1>KittenTTS</h1>
    
    {#if errorMessage}
      <div class="error-toast">{errorMessage}</div>
    {/if}
    
    <textarea 
      class="input-area" 
      bind:value={text} 
      placeholder="Type something here and I'll say it... Try 'The quick brown fox jumps over the lazy dog.'"
    ></textarea>
    
    <div class="voice-grid">
      {#each voices as voice}
        <div 
          class="voice-card {selectedVoice === voice ? 'selected' : ''}"
          onclick={() => selectedVoice = voice}
        >
          {voice}
        </div>
      {/each}
      {#if voices.length === 0}
        <div class="voice-card">Loading voices...</div>
      {/if}
    </div>
    
    <button 
      class="generate-btn" 
      onclick={generateAndPlay}
      disabled={isGenerating || !text.trim() || voices.length === 0}
    >
      {#if isGenerating}
        <div class="spinner"></div> Synthesizing...
      {:else}
        <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="5 3 19 12 5 21 5 3"></polygon></svg>
        Generate & Play
      {/if}
    </button>
  </div>
</main>

<style>
  .container {
    width: 100%;
    max-width: 800px;
    padding: 20px;
    margin: 0 auto;
  }
  .error-toast {
    background: rgba(255, 50, 50, 0.1);
    border: 1px solid rgba(255, 50, 50, 0.3);
    color: #ff6b6b;
    padding: 16px;
    border-radius: 12px;
    margin-bottom: 24px;
    text-align: center;
    font-weight: 500;
  }
</style>
