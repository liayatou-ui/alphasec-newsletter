document.addEventListener('DOMContentLoaded', () => {
    const subscribeForm = document.getElementById('subscribeForm');
    const unsubscribeForm = document.getElementById('unsubscribeForm');
    const subscribeMessage = document.getElementById('subscribeMessage');
    const unsubscribeMessage = document.getElementById('unsubscribeMessage');

    subscribeForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const email = document.getElementById('subscribeEmail').value;
        const tickers = document.getElementById('tickers').value.split(',').map(t => t.trim()).filter(t => t !== '');
        const frequency = document.getElementById('frequency').value;

        try {
            const response = await fetch('/api/subscribe', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ email, tickers, frequency }),
            });

            const data = await response.json();

            if (response.ok) {
                subscribeMessage.textContent = data.message || 'Subscription successful!';
                subscribeMessage.className = 'message success';
            } else {
                subscribeMessage.textContent = data.detail || 'Subscription failed.';
                subscribeMessage.className = 'message error';
            }
        } catch (error) {
            subscribeMessage.textContent = 'An error occurred: ' + error.message;
            subscribeMessage.className = 'message error';
        }
    });

    unsubscribeForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const email = document.getElementById('unsubscribeEmail').value;

        try {
            const response = await fetch('/api/unsubscribe', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ email }),
            });

            const data = await response.json();

            if (response.ok) {
                unsubscribeMessage.textContent = data.message || 'Unsubscription successful!';
                unsubscribeMessage.className = 'message success';
            } else {
                unsubscribeMessage.textContent = data.detail || 'Unsubscription failed.';
                unsubscribeMessage.className = 'message error';
            }
        } catch (error) {
            unsubscribeMessage.textContent = 'An error occurred: ' + error.message;
            unsubscribeMessage.className = 'message error';
        }
    });
});


