import { useState } from 'react';

export default function Scoreboard() {
  const [player, setPlayer] = useState({
    firstName: 'Ranjani',
    score: 10,
  });

  function handlePlusClick() {
    setPlayer({...player, score:++ player.score});
  }

  function handleFirstNameChange(e) {
    setPlayer({...player,
      firstName: e.target.value,
    });
  }


  return (
    <>
      <label>
        Score: <b>{player.score}</b>
        {' '}
        <button onClick={handlePlusClick}>
          +1
        </button>
      </label>
      <label>
        First name:
        <input
          value={player.firstName}
          onChange={handleFirstNameChange}
        />
        {player.firstName}
      </label>
    </>
  );
}