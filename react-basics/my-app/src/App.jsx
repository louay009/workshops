import Form from "./blah";
import Count from "./count";
import List from "./list";
import Bio from "./person";
import Traffic from "./traffic";
import List2 from "./array";
import Scoreboard from "./board";
import Roulette from "./ruoulette";
import Loading from "./loading";
import { Suspense } from "react";
export default function App() {
    return (<>
      <Bio/>
      <button onClick={() => alert('Hello!')}>
        says hi
      </button>
      <Traffic/>
      <List2/>
      <Scoreboard/>
      <Roulette/>

        <Loading/>

      </>

    );
}