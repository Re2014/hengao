const result = document.getElementById('result');

// 真顔撮影
document.getElementById('captureNormal').addEventListener('click', () => {
    fetch('/capture_normal', { method: 'POST' })
    .then(response => response.json())
    .then(data => {
        if (data.message) {
            result.textContent = data.message;
            document.getElementById('calculateScore').disabled = false;
        } else {
            result.textContent = data.error;
        }
    })
    .catch(error => console.error("エラー:", error));
});

// 変顔撮影
document.getElementById('captureFunny').addEventListener('click', () => {
    fetch('/capture_funny', { method: 'POST' })
    .then(response => response.json())
    .then(data => {
        if (data.message) {
            result.textContent = data.message;
            document.getElementById('calculateScore').disabled = false;
        } else {
            result.textContent = data.error;
        }
    })
    .catch(error => console.error("エラー:", error));
});

// 変顔度合いを計算
document.getElementById('calculateScore').addEventListener('click', () => {
    fetch('/calculate_score', { method: 'POST' })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            result.textContent = data.error;
        } else {
            result.textContent = `変顔度合いのスコア: ${data.score.toFixed(2)} - ${data.result}`;
        }
    })
    .catch(error => console.error("エラー:", error));
});
