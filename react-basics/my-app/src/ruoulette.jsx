import React, { useState } from 'react';

const Roulette = () => {
    const [chamber, setChamber] = useState(null);
    const [spinning, setSpinning] = useState(false);
    const [result, setResult] = useState('');

    const spinChamber = () => {
        setSpinning(true);
        setTimeout(() => {
            const randomChamber = Math.floor(Math.random() * 6) + 1;
            setChamber(randomChamber);
            setSpinning(false);
            if (randomChamber === 1) {
                setResult('You lose! The session will now close.');
                setTimeout(() => {
                    window.close();
                }, 2000);
            } else {
                setResult('You survived! Try again.');
            }
        }, 2000);
    };

    return (
        <div style={{ textAlign: 'center', marginTop: '50px' }}>
            <h1>Russian Roulette</h1>
            <button onClick={spinChamber} disabled={spinning}>
                {spinning ? 'Spinning...' : 'Pull the Trigger'}
            </button>
            {result && <p>{result}</p>}
        </div>
    );
};

export default Roulette;