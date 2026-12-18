import React, { useState } from "react";
import {
  Orbit,
  LayoutDashboard,
  History,
  Target,
  Clock3,
  Flame,
  BookOpen,
  Plus,
  Trash2,
} from "lucide-react";
import {
  Shell,
  Header,
  Stat,
  Panel,
  Field,
  Select,
  Empty,
  Meter,
  Loading,
  useResource,
  today,
  humanDate,
} from "./shared.jsx";
const nav = [
  { label: "Dashboard", icon: LayoutDashboard },
  { label: "Session history", icon: History },
  { label: "Study goals", icon: Target },
];
export default function App() {
  const [page, setPage] = useState("Dashboard"),
    [subject, setSubject] = useState(""),
    [minutes, setMinutes] = useState(45),
    [day, setDay] = useState(today()),
    [note, setNote] = useState(""),
    [newSubject, setNewSubject] = useState(""),
    [goal, setGoal] = useState(180);
  const r = useResource("/dashboard"),
    d = r.data;
  const log = async (e) => {
    e.preventDefault();
    if (
      await r.mutate("/sessions", "POST", {
        subject: subject || d.goals[0]?.subject,
        minutes: Number(minutes),
        day,
        note,
      })
    ) {
      setNote("");
      setMinutes(45);
    }
  };
  const add = async (e) => {
    e.preventDefault();
    if (
      await r.mutate("/goals", "POST", {
        subject: newSubject,
        weekly_minutes: Number(goal),
      })
    ) {
      setNewSubject("");
    }
  };
  const goalForm = (
    <Panel title="New study goal">
      <form className="form" onSubmit={add}>
        <Field
          label="Subject"
          value={newSubject}
          onChange={(e) => setNewSubject(e.target.value)}
          required
          maxLength={70}
          placeholder="e.g. Algorithms"
        />
        <Field
          label="Minutes per week"
          type="number"
          min="15"
          max="10080"
          value={goal}
          onChange={(e) => setGoal(e.target.value)}
          required
        />
        <button className="primary">
          <Plus size={16} /> Create goal
        </button>
      </form>
    </Panel>
  );
  const goalList = d && (
    <Panel title="Weekly targets" detail="Rolling seven-day progress">
      {d.goals.length ? (
        d.goals.map((g) => (
          <article className="goal" key={g.id}>
            <div className="spread">
              <strong>{g.subject}</strong>
              <span className="muted small">
                {g.completed} / {g.weekly_minutes} min
              </span>
            </div>
            <Meter value={(g.completed / g.weekly_minutes) * 100} />
            <span className="small muted">
              {Math.round((g.completed / g.weekly_minutes) * 100)}% of target
            </span>
          </article>
        ))
      ) : (
        <Empty text="Create your first study target." />
      )}
    </Panel>
  );
  const history = d && (
    <Panel title="Study activity" detail="">
      {d.sessions.length ? (
        d.sessions.map((s) => (
          <div className="listrow" key={s.id}>
            <div className="flex">
              <span className="stat-icon">
                <BookOpen size={17} />
              </span>
              <div>
                <strong>{s.subject}</strong>
                <div className="sub">
                  {humanDate(s.day)} · {s.note || "Study session"}
                </div>
              </div>
            </div>
            <div className="flex">
              <strong>{s.minutes}m</strong>
              <button
                className="iconbutton"
                aria-label={"Delete " + s.subject + " session"}
                onClick={() => r.mutate("/sessions/" + s.id, "DELETE")}
              >
                <Trash2 size={15} />
              </button>
            </div>
          </div>
        ))
      ) : (
        <Empty />
      )}
    </Panel>
  );
  return (
    <Shell
      brand="Orbit"
      tagline="Study tracker"
      Icon={Orbit}
      nav={nav}
      active={page}
      onNavigate={setPage}
      {...r}
      onReload={r.load}
    >
      {!d ? (
        r.loading ? (
          <Loading />
        ) : (
          <Empty text="Unable to load the workspace. Check the API and use the reload button." />
        )
      ) : (
        <>
          <Header
            title={page === "Dashboard" ? "Study overview" : page}
            description={
              page === "Dashboard"
                ? "Time spent studying over the last seven days."
                : ""
            }
          />
          {page === "Dashboard" && (
            <>
              <div className="stats">
                <Stat
                  label="This week"
                  value={d.week_minutes + " min"}
                  icon={Clock3}
                  note="Last 7 days"
                />
                <Stat
                  label="Study streak"
                  value={d.streak + " days"}
                  icon={Flame}
                  note="Consecutive active days"
                />
                <Stat
                  label="Sessions logged"
                  value={d.week_sessions}
                  icon={Target}
                  note="Last 7 days"
                />
              </div>
              <div className="columns">
                <div className="stack">
                  <Panel
                    title="Daily study time"
                    detail="Study minutes · past seven days"
                  >
                    <div className="orbit-chart">
                      {d.activity.map((x) => (
                        <div className="orbit-day" key={x.day}>
                          <span className="small muted">{x.minutes}m</span>
                          <div className="bar-track">
                            <div
                              style={{
                                height:
                                  (Math.max(0, x.minutes) /
                                    Math.max(
                                      1,
                                      ...d.activity.map((a) => a.minutes),
                                    )) *
                                    100 +
                                  "%",
                              }}
                            />
                          </div>
                          <strong>
                            {new Date(x.day + "T12:00:00").toLocaleDateString(
                              undefined,
                              { weekday: "short" },
                            )}
                          </strong>
                        </div>
                      ))}
                    </div>
                  </Panel>
                  {goalList}
                </div>
                <div className="stack">
                  <Panel title="Log a session" detail="">
                    <form className="form" onSubmit={log}>
                      <Select
                        label="Subject"
                        value={subject || d.goals[0]?.subject || ""}
                        onChange={(e) => setSubject(e.target.value)}
                      >
                        {d.goals.map((g) => (
                          <option key={g.id}>{g.subject}</option>
                        ))}
                      </Select>
                      <div className="form-grid">
                        <Field
                          label="Minutes"
                          type="number"
                          min="1"
                          max="1440"
                          required
                          value={minutes}
                          onChange={(e) => setMinutes(e.target.value)}
                        />
                        <Field
                          label="Date"
                          type="date"
                          max={today()}
                          value={day}
                          required
                          onChange={(e) => setDay(e.target.value)}
                        />
                      </div>
                      <Field
                        label="Note (optional)"
                        placeholder="What did you learn?"
                        value={note}
                        maxLength={250}
                        onChange={(e) => setNote(e.target.value)}
                      />
                      <button className="primary" disabled={!d.goals.length}>
                        <Plus size={16} /> Log session
                      </button>
                    </form>
                  </Panel>
                  {history}
                </div>
              </div>
            </>
          )}
          {page === "Session history" && history}
          {page === "Study goals" && (
            <div className="columns">
              {goalList}
              {goalForm}
            </div>
          )}
        </>
      )}
    </Shell>
  );
}
