import { useState } from "react";
import { Button, H1 } from "@blueprintjs/core";
import "./App.css";

function App() {
  const [count, setCount] = useState(0);

  return (
    <>
      <div style={{ padding: 24 }}>
        <H1>RAG Document Reader</H1>
        <Button
          intent="primary"
          text="Count is "
          onClick={() => setCount(count + 1)}
        >
          {count}
        </Button>
      </div>
    </>
  );
}

export default App
