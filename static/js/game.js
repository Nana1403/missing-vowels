/* ============================================
   GAME CONTROLLER - Missing Vowels
   ============================================ */

   const game = document.querySelector('[data-game]');


   /* ============================================
      WORD BOARD RENDERER
      ============================================ */
   
   /**
    * Renders the masked word on the board
    * @param {string} masked - The word with _ for missing letters
    */
   function renderWord(masked) {
     const board = document.querySelector('[data-word-board]');
     if (!board) return;
     
     board.replaceChildren(...[...masked].map(character => {
       const tile = document.createElement('span');
       
       if (character === ' ') {
         // Space character
         tile.className = 'space';
       } else {
         // Letter or blank tile
         tile.className = `letter${character === '_' ? ' blank' : ''}`;
         tile.textContent = character;
       }
       
       return tile;
     }));
   }
   
   
   /* ============================================
      HINT BUTTONS
      ============================================ */
   
   document.querySelectorAll('[data-hint]').forEach(button => {
     button.addEventListener('click', async () => {
       const output = document.querySelector('[data-hint-output]');
       
       // Disable button to prevent spam
       button.disabled = true;
       
       try {
         // Fetch hint from server
         const response = await fetch(button.dataset.url, {
           method: 'POST',
           headers: { 'Content-Type': 'application/json' },
           body: JSON.stringify({ kind: button.dataset.hint })
         });
         
         const data = await response.json();
         
         // Handle error response
         if (!response.ok) throw new Error(data.error);
         
         // Update remaining hints count
         document.querySelector('[data-hints]').textContent = data.hints;
         
         // Handle different hint types
         if (data.kind === 'vowel') {
           // Reveal vowel: re-render the board
           renderWord(data.value);
           
         } else if (data.kind === 'category') {
           // Reveal category: update and show category
           const category = document.querySelector('[data-category]');
           category.textContent = `✦ ${data.value}`;
           category.classList.remove('hidden-category');
           
         } else {
           // Definition or other hint: show in output area
           output.textContent = data.value;
         }
         
       } catch (error) {
         // Show error message
         output.textContent = error.message || 'That hint could not be loaded.';
         
       } finally {
         // Re-enable button
         button.disabled = false;
       }
     });
   });
   
   
   /* ============================================
      TIMER / COUNTDOWN
      ============================================ */
   
   if (game) {
     // Get initial seconds from data attribute
     let seconds = Number(game.dataset.seconds);
     const timer = document.querySelector('[data-timer]');
     let sent = false;
     
     // Start countdown interval
     const interval = window.setInterval(async () => {
       // Decrement seconds (minimum 0)
       seconds = Math.max(0, seconds - 1);
       timer.textContent = seconds;
       
       // Visual warning when 5 seconds or less remaining
       if (seconds <= 5) {
         timer.closest('.timer').style.color = '#f06b6b';
       }
       
       // Handle timeout when seconds reach 0
       if (seconds === 0 && !sent) {
         sent = true;
         window.clearInterval(interval);
         
         // Notify server of timeout
         const response = await fetch(game.dataset.timeoutUrl, {
           method: 'POST'
         });
         
         const data = await response.json();
         
         // Redirect to next page (results or next round)
         window.location.assign(data.next);
       }
     }, 1000);
   }