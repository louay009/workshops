import { useState,useEffect } from "react";



function handleRedChange(e) {
  setRed(e.target.value);
}
export default function Traffic() {
    let [light , setLight] = useState("red");
    useEffect(() => {
        const interval = setInterval(() => {
          if (light === "red") {
            setLight("green");
          } else if (light === "green") {
            setLight("yellow");
          } else {
            setLight("red");
          }
        }, 1000);
        return () => clearInterval(interval);
      },);
    function clickHandler() {
        if (light === "red") {
          setLight("green");
        
        } else if (light === "green") {
          setLight("yellow");
        } else {
          setLight("red");
        }
      }
    

    return(
    <>
    <div style={{background:light}}>{light}</div>
    <button onClick={() => clickHandler()}>hehehehe</button></>);
}