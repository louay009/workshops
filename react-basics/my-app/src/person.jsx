const person = {
    name:"abdou", 
    study:"cs"
}

export default function Bio() {
  return (
  <>
    <div className="intro">
      <h1>Welcome to my website!</h1>
    </div>
    <p className="summary">
      About me: {person.name} is a {person.study} student.
    </p>
    </>
  );}