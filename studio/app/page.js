const sections = [
  { title: 'Foundations', start: 1, end: 6 },
  { title: 'Storage and modeling', start: 7, end: 12 },
  { title: 'Orchestration and streaming', start: 13, end: 18 },
  { title: 'Reliability and governance', start: 19, end: 24 },
  { title: 'Serving and ML', start: 25, end: 28 },
  { title: 'Capstone', start: 29, end: 32 },
];

export default function Home() {
  return (
    <>
      <div className="intro">
        <h1>Weekly lab outcomes</h1>
        <p>Browse the 32-week course. Open a week to see the results published by its Python lab.</p>
      </div>
      <div className="course-grid">
        {sections.map(({ title, start, end }) => (
          <section className="course-section" key={start}>
            <h2>{title}</h2>
            <ul className="week-list">
              {Array.from({ length: end - start + 1 }, (_, index) => start + index).map((week) => (
                <li key={week}><a href={`/weeks/${week}`}>Week {week}</a></li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </>
  );
}
