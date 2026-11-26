<script lang="ts">
  import Button from '$lib/components/Button.svelte';
  import { tick } from 'svelte';

  type Sender = 'user' | 'bot';

  interface Message {
    id: string;
    text: string;
    sender: Sender;
  }

  let messages: Message[] = [
    {
      id: crypto.randomUUID(),
      text: "Hi! I'm your assistant. How can I help you today?",
      sender: 'bot'
    }
  ];

  let input = '';
  let isTyping = false;
  let bottom: HTMLDivElement | null = null;
  let textareaEl: HTMLTextAreaElement | null = null;
  let abortController: AbortController | null = null;

  async function scrollToBottom() {
    await tick();
    bottom?.scrollIntoView({ behavior: 'smooth' });
  }

  $: if (messages) {
    scrollToBottom();
  }

  async function sendMessage() {
    if (!input.trim()) return;

    abortController?.abort();
    abortController = new AbortController();

    const userText = input;
    input = '';
    isTyping = true;

    messages = [
      ...messages,
      { id: crypto.randomUUID(), text: userText, sender: 'user' }
    ];

    if (textareaEl) {
      textareaEl.style.height = '40px';
    }

    try {
      const res = await fetch('/api/chatbot/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userText }),
        signal: abortController.signal
      });

      const data = await res.json();

      messages = [
        ...messages,
        { id: crypto.randomUUID(), text: data.answer, sender: 'bot' }
      ];
    } catch (err: unknown) { 
      if (err instanceof Error && err.name !== 'AbortError') {
        messages = [
          ...messages,
          {
            id: crypto.randomUUID(),
            text: 'Oops! Something went wrong.',
            sender: 'bot'
          }
        ];
      }
    } finally {
      isTyping = false;
      abortController = null;
    }
  }

  export function stopChat() {
    abortController?.abort();
    isTyping = false;
    abortController = null;
  }
</script>

<!-- UI -->
<div class="flex flex-col h-full max-h-full overflow-hidden">
  <div class="flex-1 overflow-y-auto p-4 space-y-3">
    {#each messages as msg (msg.id)}
      
      <div class="flex {msg.sender === 'user' ? 'justify-end' : 'justify-start'}">
        <div class="px-4 py-2 rounded-lg text-sm max-w-[80%]
          {msg.sender === 'user'
            ? 'bg-blue-500 text-white'
            : 'bg-gray-100'}">
          {msg.text}
        </div>
      </div>
    {/each}

    {#if isTyping}
      <div class="text-sm text-gray-400">Assistant is typing…</div>
    {/if}

    <div bind:this={bottom}></div>
  </div>

  <div class="border-t p-3 flex gap-2 items-end flex-shrink-0">
    <textarea
      bind:this={textareaEl}
      bind:value={input}
      rows="1"
      placeholder="Type a message..."
      class="flex-1 border rounded px-3 py-2 resize-none"
      style="height: 40px; max-height: 120px; overflow-y: auto;"
      on:input={(e) => {
        const target = e.target as HTMLTextAreaElement;
        target.style.height = '40px';
        target.style.height = Math.min(target.scrollHeight, 120) + 'px';
      }}
      on:keydown={(e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
          e.preventDefault();
          sendMessage();
        }
      }}
    ></textarea>
    <Button
      type="button"
      onclick={sendMessage}
      class="bg-blue hover:text-blue flex-shrink-0"
      style="height: 40px;"
      disabled={isTyping}
    >
      Send
    </Button>
  </div>
</div>
