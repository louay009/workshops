import React, { useEffect } from "react";
import { useState} from "react";

export default function Loading() {
    const [data, setData] = useState(null);
    useEffect(()=>{
        async function getdat() {
            const res = await fetch("https://65be738adcfcce42a6f27f06.mockapi.io/myproject/users")
            const d = await res.json();
                 setData(d);
        }
        getdat();
    },[])



    if (data === null) {
        return <div>Loading...</div>;
    }
    return (
        <div>
            {data.map((user) => (
                <div key={user.id} > {user.first_name}</div>
            ))}
        </div>
    );};