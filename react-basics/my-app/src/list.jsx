export default function List() {
    const array = [1, 2, 3, 4, 5];
    return (
        <div>
            <h2>List</h2>
            <ul>
                {array.map((item) => (
                    <li key={item}>{item}</li>
                ))}
            </ul>
        </div>
    );

};
