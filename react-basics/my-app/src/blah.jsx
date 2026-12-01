import { useState } from "react";

export default function Form() {

    let [firstName, setFirstName] = useState(""); ;
  
    function handleFirstNameChange(e) {
      setFirstName(e.target.value);
    }
  
  
    return (
      <form onSubmit={e => e.preventDefault()}>
        <input
          placeholder="First name"
          value={firstName}
          onChange={handleFirstNameChange}
        />
        <h1>Hi, {firstName}</h1>
      </form>
    );
  }