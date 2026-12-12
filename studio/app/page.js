import { studyPlan } from '../lib/study-plan.mjs';

export default function Home() {
  return (
    <>
      <div className="intro">
        <h1>Ten-week data engineering course</h1>
        <p>Allow 18–24 hours each week for the project pair, roadmap topics and a production exercise.</p>
      </div>
      <ol className="course-grid study-plan">
        {studyPlan.map(({ lab, topic, project, drill, supporting }, index) => (
          <li className="course-section" key={lab}>
            <h2><a href={`/weeks/${lab}`}>Week {index + 1} · {topic}</a></h2>
            <p>Lab {lab} · Build {project}</p>
            <p>{drill}</p>
            <ul className="week-list" aria-label="Required supporting labs">
              {supporting.map((id) => <li key={id}><a href={`/weeks/${id}`}>Lab {id}</a></li>)}
            </ul>
          </li>
        ))}
      </ol>
    </>
  );
}
