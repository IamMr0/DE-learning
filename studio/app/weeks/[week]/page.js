import { notFound } from 'next/navigation';
import { LAST_WEEK, parseWeek, readWeek } from '../../../lib/week-data.mjs';

export const dynamic = 'force-dynamic';

export async function generateMetadata({ params }) {
  const week = parseWeek((await params).week);
  return week === null ? {} : { title: `Week ${week}` };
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

  const result = await readWeek(week);
  if (result.status !== 'ready' && result.status !== 'unpublished') {
    throw new Error(`Week ${week} data could not be loaded (${result.status}).`);
  }

  return (
    <>
      <nav className="breadcrumb" aria-label="Breadcrumb"><a href="/">All weeks</a> / Week {week}</nav>
      {result.status === 'ready' ? (
        <>
          <div className="intro">
            <h1>{result.outcome.title}</h1>
            <p>{result.outcome.summary}</p>
          </div>
          <OutcomeTable columns={result.outcome.columns} rows={result.outcome.rows} />
          <p className="artifact-link"><a href={`/api/weeks/${week}`}>View Week {week} outcome as JSON</a></p>
        </>
      ) : (
        <div className="intro">
          <h1>Week {week}</h1>
          <p>No outcome has been published for this week yet.</p>
          <p>From the repository root, publish the lab outcome and reload this page.</p>
          <pre><code>{`python -m project.weeks --week ${week} --output .lab/studio`}</code></pre>
        </div>
      )}
      <nav className="week-nav" aria-label="Adjacent weeks">
        {week > 1 && <a href={`/weeks/${week - 1}`}>← Week {week - 1}</a>}
        {week < LAST_WEEK && <a href={`/weeks/${week + 1}`}>Week {week + 1} →</a>}
      </nav>
    </>
  );
}
