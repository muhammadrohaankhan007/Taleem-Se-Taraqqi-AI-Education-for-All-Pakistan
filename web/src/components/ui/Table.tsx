import React from 'react';

export interface TableColumn<T> {
  key: string;
  header: string;
  numeric?: boolean;
  render: (row: T) => React.ReactNode;
}

export interface TableProps<T> {
  columns: TableColumn<T>[];
  rows: T[];
  rowKey: (row: T) => string;
  sourceCaption?: React.ReactNode;
  emptyText?: string;
}

export function Table<T>({ columns, rows, rowKey, sourceCaption, emptyText }: TableProps<T>) {
  if (rows.length === 0 && emptyText) {
    return <p className="type-small text-ink-muted py-4">{emptyText}</p>;
  }

  return (
    <div className="space-y-3">
      <div className="overflow-x-auto border border-border rounded-card bg-surface-raised">
        <table className="w-full text-start border-collapse">
          <thead>
            <tr className="bg-surface-subtle border-b border-border text-ink-muted">
              {columns.map((col) => (
                <th
                  key={col.key}
                  scope="col"
                  className={`px-4 py-3 type-caption font-semibold ${
                    col.numeric ? 'text-end' : 'text-start'
                  }`}
                >
                  {col.header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {rows.map((row) => (
              <tr key={rowKey(row)} className="hover:bg-surface-subtle/50">
                {columns.map((col) => (
                  <td
                    key={col.key}
                    className={`px-4 py-3 type-small text-ink ${
                      col.numeric ? 'text-end tabular-nums font-medium' : 'text-start'
                    }`}
                  >
                    {col.render(row)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {sourceCaption && <p className="type-caption text-ink-muted">{sourceCaption}</p>}
    </div>
  );
}
