import { useState } from "react";

export default function List2() {
  const [object, setObject] = useState({name:"user1", study:"cs"});

  function addUser() {
    setObject({...object, name:"louai"});
  }

  return (
    <div>
      {object.name}
      {object.study}
      <button onClick={addUser}>add third user</button>
    </div>
  );
}