import { notFound } from 'next/navigation';
import { LAST_WEEK, parseWeek, readWeek } from '../../../lib/week-data.mjs';
import { studyPlan } from '../../../lib/study-plan.mjs';

export const dynamic = 'force-dynamic';

export async function generateMetadata({ params }) {
  const week = parseWeek((await params).week);
  return week === null ? {} : { title: `Lab ${week}` };
}

function OutcomeTable({ columns, rows }) {
  if (rows.length === 0) return <p>No data rows were published for this outcome.</p>;

  return (
    <div className="table-scroll" role="region" aria-label="Published outcome table" tabIndex={0}>
      <table>
        <caption>Published outcome · {rows.length} {rows.length === 1 ? 'row' : 'rows'}</caption>
        <thead>
          <tr>{columns.map((column, index) => <th key={index} scope="col">{column}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row, rowIndex) => (
            <tr key={rowIndex}>
              {row.map((cell, columnIndex) => <td key={columnIndex}>{cell}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default async function WeekPage({ params }) {
  const week = parseWeek((await params).week);
  if (week === null) notFound();
  const index = studyPlan.findIndex(({ lab }) => lab === week);
  const supportingWeek = studyPlan.findIndex(({ supporting }) => supporting.includes(week));
  const studyWeek = (index < 0 ? supportingWeek : index) + 1;
  const label = `Study week ${studyWeek} · ${index < 0 ? 'Supporting lab' : 'Lab'} ${week}`;

  const result = await readWeek(week);
  if (result.status !== 'ready' && result.status !== 'unpublished') {
    throw new Error(`Week ${week} data could not be loaded (${result.status}).`);
  }

  return (
    <>
      <nav className="breadcrumb" aria-label="Breadcrumb"><a href="/">Course index</a> / {label}</nav>
      {result.status === 'ready' ? (
        <>
          <div className="intro">
            <h1>{result.outcome.title}</h1>
            <p>{result.outcome.summary}</p>
          </div>
          <OutcomeTable columns={result.outcome.columns} rows={result.outcome.rows} />
          <p className="artifact-link"><a href={`/api/weeks/${week}`}>View lab outcome as JSON</a></p>
        </>
      ) : (
        <div className="intro">
          <h1>{index < 0 ? label : studyPlan[index].topic}</h1>
          <p>No outcome has been published for this lab yet.</p>
          <p>From the repository root, publish the lab outcome and reload this page.</p>
          <pre><code>{`python -m project.weeks --lab ${week} --output .lab/studio`}</code></pre>
        </div>
      )}
      <nav className="week-nav" aria-label="Adjacent weeks">
        {index > 0 && <a href={`/weeks/${studyPlan[index - 1].lab}`}>← Study week {index}</a>}
        {index >= 0 && index + 1 < studyPlan.length && <a href={`/weeks/${studyPlan[index + 1].lab}`}>Study week {index + 2} →</a>}
        {index < 0 && week > 1 && <a href={`/weeks/${week - 1}`}>← Lab {week - 1}</a>}
        {index < 0 && week < LAST_WEEK && <a href={`/weeks/${week + 1}`}>Lab {week + 1} →</a>}
      </nav>
    </>
  );
}
