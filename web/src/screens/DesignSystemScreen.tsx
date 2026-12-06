import React, { useState } from 'react';
import {
  Button,
  IconButton,
  Input,
  Select,
  SearchField,
  ChoiceRow,
  Card,
  Notice,
  Chip,
  Stat,
  ProgressBar,
  Tabs,
  Stepper,
  ListRow,
  Modal,
  Table,
  ListenButton,
} from '../components/ui';
import { Settings, MapPin } from 'lucide-react';

export const DesignSystemScreen: React.FC = () => {
  const [tab, setTab] = useState('one');
  const [checked, setChecked] = useState(true);
  const [selectedRow, setSelectedRow] = useState('ryk');
  const [modalOpen, setModalOpen] = useState(false);

  return (
    <div className="container-page py-12 space-y-12">
      <header className="space-y-2 border-b border-border pb-6">
        <p className="type-caption font-semibold uppercase tracking-wide text-brand-600">
          Dev-only design system preview
        </p>
        <h1 className="type-h1">Taleem Se Taraqqi Design System</h1>
        <p className="type-lead text-ink-muted">
          Tokens, typography scale, and reusable UI primitives from web/src/components/ui/.
        </p>
      </header>

      <section className="space-y-4">
        <h2 className="type-h2">Typography Scale</h2>
        <Card className="space-y-3">
          <p className="type-display">Display — Learn to Read</p>
          <p className="type-h1">Heading 1 — District Hub</p>
          <p className="type-h2">Heading 2 — How it works</p>
          <p className="type-h3">Heading 3 — Section title</p>
          <p className="type-lead text-ink-muted">Lead paragraph for section introductions.</p>
          <p className="type-body">Body text (17px mobile / 18px desktop; +2px in Urdu and Sindhi).</p>
          <p className="type-small text-ink-muted">Small text (14px) for form labels and helpers.</p>
          <p className="type-caption text-ink-muted">Caption (13px) for official data source lines.</p>
        </Card>
      </section>

      <section className="space-y-4">
        <h2 className="type-h2">Buttons & Listen Control</h2>
        <Card className="flex flex-wrap items-center gap-3">
          <Button variant="primary">Primary Action</Button>
          <Button variant="secondary">Secondary</Button>
          <Button variant="ghost">Ghost Link</Button>
          <Button variant="danger">Delete Data</Button>
          <IconButton label="Settings">
            <Settings strokeWidth={1.75} className="w-5 h-5" />
          </IconButton>
          <ListenButton text="Sample reading text for voice check." testId="design-listen-btn" />
        </Card>
      </section>

      <section className="space-y-4">
        <h2 className="type-h2">Form Controls & Choice Rows</h2>
        <Card className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Input label="Learner name" placeholder="e.g. Amina" helperText="Shown on this device only." />
          <Select label="Province">
            <option value="punjab">Punjab</option>
            <option value="sindh">Sindh</option>
          </Select>
          <SearchField label="Search district" placeholder="Type district name..." />
          <div className="space-y-2">
            <ChoiceRow
              label="Crop farming"
              description="Wheat, rice, cotton, sugarcane"
              selected={checked}
              onToggle={() => setChecked((v) => !v)}
            />
          </div>
        </Card>
      </section>

      <section className="space-y-4">
        <h2 className="type-h2">Notices, Chips, Stepper & Progress</h2>
        <div className="space-y-4">
          <Stepper
            steps={[
              { id: 'lang', label: 'Language' },
              { id: 'area', label: 'Area' },
              { id: 'goals', label: 'Goals' },
            ]}
            currentIndex={1}
          />
          <ProgressBar value={50} label="Lesson progress" />
          <div className="flex flex-wrap gap-2">
            <Chip tone="neutral">Neutral</Chip>
            <Chip tone="brand">Tier A</Chip>
            <Chip tone="success">Mastered</Chip>
            <Chip tone="warning">AI draft</Chip>
          </div>
          <Notice tone="draft" title="Draft content">
            Lessons and translations are AI-drafted and awaiting native speaker review.
          </Notice>
          <Notice tone="info">Provincial context shown where district tables are pending.</Notice>
          <Notice tone="warning">Approximate pronunciation via Hindi voice.</Notice>
          <Notice tone="danger">Educational awareness only — never medical dosing.</Notice>
        </div>
      </section>

      <section className="space-y-4">
        <h2 className="type-h2">Tabs, ListRows, Stats, Table & Modal</h2>
        <Card className="space-y-6">
          <Tabs
            ariaLabel="Example tabs"
            activeId={tab}
            onChange={setTab}
            items={[
              { id: 'one', label: 'Overview' },
              { id: 'two', label: 'Crops' },
            ]}
          />
          <div className="border border-border rounded-card overflow-hidden">
            <ListRow
              title="Rahim Yar Khan"
              subtitle="Punjab"
              leadingIcon={<MapPin strokeWidth={1.75} className="w-4 h-4" />}
              meta={<Chip tone="brand">Tier A</Chip>}
              selected={selectedRow === 'ryk'}
              onClick={() => setSelectedRow('ryk')}
            />
            <ListRow
              title="Larkana"
              subtitle="Sindh"
              leadingIcon={<MapPin strokeWidth={1.75} className="w-4 h-4" />}
              meta={<Chip tone="brand">Tier A</Chip>}
              selected={selectedRow === 'larkana'}
              onClick={() => setSelectedRow('larkana')}
            />
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <Stat label="Population (Census 2023)" value="5,564,703" source="PBS Census 2023" />
            <Stat label="Land Area" value="11,880" unit="sq km" source="PBS Census 2023" />
            <Stat label="Urban Share" value="22.12%" source="PBS Census 2023" />
          </div>
          <Table
            columns={[
              { key: 'crop', header: 'Crop', render: (r) => r.crop },
              { key: 'area', header: 'Area (Acres)', numeric: true, render: (r) => r.area },
            ]}
            rows={[
              { crop: 'Wheat', area: '748,012' },
              { crop: 'Cotton', area: '425,110' },
            ]}
            rowKey={(r) => r.crop}
            sourceCaption="Source: MNFSR Crops Area & Production 2024-25"
          />
          <div>
            <Button variant="secondary" onClick={() => setModalOpen(true)}>
              Open Sample Modal
            </Button>
          </div>
        </Card>
      </section>

      <Modal
        open={modalOpen}
        title="Sample Modal"
        closeLabel="Close modal"
        onClose={() => setModalOpen(false)}
      >
        <p className="type-body text-ink-muted">Modal overlay using the single shadow token.</p>
      </Modal>
    </div>
  );
};
