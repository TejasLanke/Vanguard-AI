"use client";

import { useEffect, useState } from "react";
import {
  Bot,
  CheckCircle2,
  KeyRound,
  Moon,
  Pencil,
  PlugZap,
  Power,
  Settings2,
  SlidersHorizontal,
  Sun,
  X,
} from "lucide-react";
import {
  changePassword,
  getProfile,
  getSettings,
  listConnections,
  saveConnection,
  testConnection,
  testSavedConnection,
  updateConnection,
  updateGeminiSettings,
  updateProfile,
  updateSettings,
} from "@/lib/api";
import type { SavedConnection, UserProfile, WorkspaceSettings } from "@/types";
import { Button } from "@/components/ui/Button";

const tabs = [
  { id: "general", label: "General", icon: Settings2 },
  { id: "connections", label: "SIEM Connections", icon: PlugZap },
  { id: "intelligence", label: "Intelligence Management", icon: Bot },
  { id: "preferences", label: "User Preferences", icon: SlidersHorizontal },
] as const;

type SettingsTab = (typeof tabs)[number]["id"];
type ConnectionDraft = {
  name: string;
  connection_type: "elastic" | "wazuh";
  url: string;
  username: string;
  password: string;
  api_key: string;
  verify_ssl: boolean;
};

const emptyConnection: ConnectionDraft = {
  name: "Wazuh Indexer",
  connection_type: "wazuh",
  url: "",
  username: "",
  password: "",
  api_key: "",
  verify_ssl: false,
};
const inputClass = "min-h-11 w-full rounded-lg border border-line bg-surface px-3 text-sm text-ink outline-none placeholder:text-muted focus:border-primary";

export interface SettingsPanelProps {
  open: boolean;
  onClose: () => void;
}

export function SettingsPanel({ open, onClose }: SettingsPanelProps) {
  const [active, setActive] = useState<SettingsTab>("general");
  const [settings, setSettings] = useState<WorkspaceSettings>();
  const [profile, setProfile] = useState<UserProfile>();
  const [connections, setConnections] = useState<SavedConnection[]>([]);
  const [connection, setConnection] = useState<ConnectionDraft>(emptyConnection);
  const [editingConnectionId, setEditingConnectionId] = useState<string>();
  const [useApiKey, setUseApiKey] = useState(false);
  const [geminiKey, setGeminiKey] = useState("");
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [notice, setNotice] = useState<string>();
  const [error, setError] = useState<string>();
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    if (!open) return;
    setNotice(undefined);
    setError(undefined);
    void Promise.all([getSettings(), getProfile(), listConnections()])
      .then(([loadedSettings, loadedProfile, loadedConnections]) => {
        setSettings(loadedSettings);
        setProfile(loadedProfile);
        setConnections(loadedConnections);
        document.documentElement.classList.toggle("dark", loadedSettings.dark_mode);
      })
      .catch((reason: unknown) => {
        setError(reason instanceof Error ? reason.message : "Settings could not be loaded.");
      });
  }, [open]);

  useEffect(() => {
    const handleConnectionAction = (event: Event) => {
      const detail = (event as CustomEvent<{ action: "connect" | "edit"; connection: SavedConnection }>).detail;
      if (detail.action === "edit") editSavedConnection(detail.connection);
      if (detail.action === "connect") void connectSavedConnection(detail.connection);
    };
    window.addEventListener("vanguard:connection-action", handleConnectionAction);
    return () => window.removeEventListener("vanguard:connection-action", handleConnectionAction);
  }, [settings]);

  async function toggleAppearance() {
    if (!settings) return;
    const updated = { ...settings, dark_mode: !settings.dark_mode };
    setSettings(updated);
    document.documentElement.classList.toggle("dark", updated.dark_mode);
    try {
      setSettings(await updateSettings(updated));
    } catch (reason) {
      setSettings(settings);
      document.documentElement.classList.toggle("dark", settings.dark_mode);
      setError(reason instanceof Error ? reason.message : "Appearance preference could not be saved.");
    }
  }

  async function saveProfile() {
    if (!profile) return;
    setIsSaving(true); setError(undefined);
    try {
      setProfile(await updateProfile(profile.display_name?.trim() || profile.email.split("@")[0]));
      setNotice("Profile settings saved.");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Profile settings could not be saved.");
    } finally { setIsSaving(false); }
  }

  async function savePassword() {
    setIsSaving(true); setError(undefined);
    try {
      await changePassword(currentPassword, newPassword);
      setCurrentPassword(""); setNewPassword(""); setNotice("Password changed successfully.");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Password could not be changed.");
    } finally { setIsSaving(false); }
  }

  async function saveSiemConnection() {
    setIsSaving(true); setError(undefined);
    try {
      const draft = {
        ...connection,
        username: connection.username || undefined,
        password: connection.password || undefined,
        api_key: connection.api_key || undefined,
      };
      if (editingConnectionId && !draft.password && !draft.api_key) {
        throw new Error("Re-enter the password or API key before updating a connection.");
      }
      const test = await testConnection(draft);
      if (test.status !== "Connected") throw new Error(`${test.status}: ${test.message}`);
      const saved = editingConnectionId
        ? await updateConnection(editingConnectionId, draft)
        : await saveConnection(draft);
      setConnections((current) => editingConnectionId
        ? current.map((item) => item.id === saved.id ? saved : item)
        : [...current, saved]);
      if (settings) {
        setSettings(await updateSettings({
          ...settings,
          default_connection: saved.connection_type,
          default_connection_id: saved.id,
        }));
      }
      window.dispatchEvent(new Event("vanguard:connection-updated"));
      setConnection(emptyConnection); setUseApiKey(false); setEditingConnectionId(undefined);
      setNotice(editingConnectionId ? "Connection updated and selected." : "Connection saved and selected for new investigations.");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Connection could not be saved.");
    } finally { setIsSaving(false); }
  }

  function editSavedConnection(item: SavedConnection) {
    setConnection({
      name: item.name,
      connection_type: item.connection_type,
      url: item.url,
      username: item.username ?? "",
      password: "",
      api_key: "",
      verify_ssl: item.verify_ssl,
    });
    setUseApiKey(false);
    setEditingConnectionId(item.id);
  }

  async function connectSavedConnection(item: SavedConnection) {
    if (!settings) return;
    setIsSaving(true); setError(undefined);
    try {
      const test = await testSavedConnection(item.id);
      if (test.status !== "Connected") throw new Error(`${test.status}: ${test.message}`);
      setSettings(await updateSettings({
        ...settings,
        default_connection: item.connection_type,
        default_connection_id: item.id,
      }));
      window.dispatchEvent(new Event("vanguard:connection-updated"));
      setNotice(`${item.name} is now the active SIEM connection.`);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "The saved connection could not be activated.");
    } finally { setIsSaving(false); }
  }

  async function runConnectionTest() {
    setIsSaving(true); setError(undefined);
    try {
      const result = await testConnection({
        ...connection,
        username: connection.username || undefined,
        password: connection.password || undefined,
        api_key: connection.api_key || undefined,
      });
      setNotice(`${result.status}: ${result.message}`);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Connection test failed.");
    } finally { setIsSaving(false); }
  }

  async function saveIntelligence() {
    if (!settings) return;
    setIsSaving(true); setError(undefined);
    try {
      setSettings(await updateGeminiSettings(geminiKey || undefined, settings.model_name, settings.temperature));
      setGeminiKey(""); setNotice("Gemini settings saved securely.");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Gemini settings could not be saved.");
    } finally { setIsSaving(false); }
  }

  async function savePreferences() {
    if (!settings) return;
    setIsSaving(true); setError(undefined);
    try {
      setSettings(await updateSettings(settings));
      setNotice("Preference saved.");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Preference could not be saved.");
    } finally { setIsSaving(false); }
  }

  if (!open) return null;

  return <div className="fixed inset-0 z-50 flex items-center justify-center bg-ink/60 p-3 backdrop-blur-sm" role="dialog" aria-modal="true" aria-labelledby="settings-title"><section className="flex h-[min(760px,calc(100vh-24px))] w-full max-w-5xl overflow-hidden rounded-2xl border border-line bg-surface shadow-2xl"><aside className="hidden w-64 shrink-0 border-r border-line bg-canvas p-3 md:block"><button type="button" onClick={onClose} aria-label="Close settings" className="mb-4 flex h-10 w-10 items-center justify-center rounded-lg text-muted hover:bg-primary/10 hover:text-ink"><X size={21} /></button><nav className="space-y-1">{tabs.map((tab) => { const TabIcon = tab.icon; return <button key={tab.id} type="button" onClick={() => setActive(tab.id)} className={active === tab.id ? "flex w-full items-center gap-3 rounded-lg bg-primary/10 px-3 py-3 text-left text-sm font-semibold text-primary" : "flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm font-semibold text-muted hover:bg-primary/5 hover:text-ink"}><TabIcon size={18} />{tab.label}</button>; })}</nav></aside><div className="min-w-0 flex-1 overflow-y-auto"><div className="flex items-center justify-between border-b border-line px-5 py-4 md:px-7"><div><h2 id="settings-title" className="text-xl font-semibold">{tabs.find((tab) => tab.id === active)?.label}</h2><p className="mt-1 text-sm text-muted">Settings are private to your account.</p></div><button type="button" onClick={onClose} aria-label="Close settings" className="flex h-10 w-10 items-center justify-center rounded-lg text-muted hover:bg-primary/10 hover:text-ink"><X size={21} /></button></div><div className="p-5 md:p-7">{active === "general" && <GeneralSettings settings={settings} profile={profile} setProfile={setProfile} currentPassword={currentPassword} newPassword={newPassword} onCurrentPassword={setCurrentPassword} onNewPassword={setNewPassword} onToggleAppearance={toggleAppearance} onSaveProfile={saveProfile} onSavePassword={savePassword} isSaving={isSaving} />}{active === "connections" && <ConnectionSettings settings={settings} connections={connections} connection={connection} useApiKey={useApiKey} onConnection={setConnection} onUseApiKey={setUseApiKey} onSave={saveSiemConnection} onTest={runConnectionTest} isSaving={isSaving} />}{active === "intelligence" && <IntelligenceSettings settings={settings} geminiKey={geminiKey} onGeminiKey={setGeminiKey} onSettings={setSettings} onSave={saveIntelligence} isSaving={isSaving} />}{active === "preferences" && <PreferencesSettings settings={settings} onSettings={setSettings} onSave={savePreferences} isSaving={isSaving} />}{notice && <p className="mt-5 flex items-center gap-2 rounded-lg bg-green-500/10 px-4 py-3 text-sm text-success" role="status"><CheckCircle2 size={17} />{notice}</p>}{error && <p className="mt-5 rounded-lg bg-red-100 px-4 py-3 text-sm text-danger" role="alert">{error}</p>}</div></div></section></div>;
}

function Field({ label, children }: { label: string; children: React.ReactNode }) { return <label className="block text-sm font-semibold text-muted"><span>{label}</span><div className="mt-2">{children}</div></label>; }

function GeneralSettings({ settings, profile, setProfile, currentPassword, newPassword, onCurrentPassword, onNewPassword, onToggleAppearance, onSaveProfile, onSavePassword, isSaving }: { settings?: WorkspaceSettings; profile?: UserProfile; setProfile: (value: UserProfile) => void; currentPassword: string; newPassword: string; onCurrentPassword: (value: string) => void; onNewPassword: (value: string) => void; onToggleAppearance: () => Promise<void>; onSaveProfile: () => Promise<void>; onSavePassword: () => Promise<void>; isSaving: boolean }) { if (!settings || !profile) return <p className="text-muted">Loading account settings…</p>; return <div className="space-y-8"><section><h3 className="text-base font-semibold">Appearance and profile</h3><div className="mt-5 grid gap-5 md:grid-cols-2"><Field label="Display name"><input className={inputClass} value={profile.display_name ?? ""} onChange={(event) => setProfile({ ...profile, display_name: event.target.value })} placeholder="Your display name" /></Field><Field label="Role"><input className={`${inputClass} cursor-not-allowed text-muted`} value={profile.role} readOnly /></Field><Field label="Account email"><input className={`${inputClass} cursor-not-allowed text-muted`} value={profile.email} readOnly /></Field><span className="block text-sm font-semibold text-muted">Appearance<button type="button" role="switch" aria-checked={settings.dark_mode} onClick={() => void onToggleAppearance()} className="mt-2 flex min-h-11 w-full items-center justify-between rounded-lg border border-line bg-surface px-3 text-sm text-ink transition hover:border-primary"><span className="flex items-center gap-2">{settings.dark_mode ? <Moon size={17} className="text-primary" /> : <Sun size={17} className="text-primary" />}{settings.dark_mode ? "Dark" : "Light"}</span><span className={settings.dark_mode ? "relative h-6 w-11 rounded-full bg-primary after:absolute after:right-1 after:top-1 after:h-4 after:w-4 after:rounded-full after:bg-white" : "relative h-6 w-11 rounded-full bg-line after:absolute after:left-1 after:top-1 after:h-4 after:w-4 after:rounded-full after:bg-white"} /></button></span></div><div className="mt-5 flex justify-end"><Button onClick={onSaveProfile} disabled={isSaving}>Save profile</Button></div></section><section className="border-t border-line pt-7"><div className="flex items-center gap-2"><KeyRound size={18} className="text-primary" /><h3 className="text-base font-semibold">Change password</h3></div><div className="mt-5 grid gap-5 md:grid-cols-2"><Field label="Current password"><input className={inputClass} type="password" value={currentPassword} onChange={(event) => onCurrentPassword(event.target.value)} /></Field><Field label="New password"><input className={inputClass} type="password" minLength={12} value={newPassword} onChange={(event) => onNewPassword(event.target.value)} /></Field></div><div className="mt-5 flex justify-end"><Button variant="secondary" onClick={onSavePassword} disabled={isSaving || !currentPassword || newPassword.length < 12}>Update password</Button></div></section></div>; }

function ConnectionSettings({ settings, connections, connection, useApiKey, onConnection, onUseApiKey, onSave, onTest, isSaving }: { settings?: WorkspaceSettings; connections: SavedConnection[]; connection: ConnectionDraft; useApiKey: boolean; onConnection: (value: ConnectionDraft) => void; onUseApiKey: (value: boolean) => void; onSave: () => Promise<void>; onTest: () => Promise<void>; isSaving: boolean }) { const update = <K extends keyof ConnectionDraft>(key: K, value: ConnectionDraft[K]) => onConnection({ ...connection, [key]: value }); const act = (action: "connect" | "edit", item: SavedConnection) => window.dispatchEvent(new CustomEvent("vanguard:connection-action", { detail: { action, connection: item } })); return <div className="space-y-7"><section><h3 className="text-base font-semibold">Saved connections</h3><p className="mt-1 text-sm text-muted">The selected connection is used by the assistant. Credentials are encrypted on the server and never returned to this browser.</p><div className="mt-4 grid gap-3">{connections.length === 0 ? <p className="rounded-lg border border-dashed border-line p-4 text-sm text-muted">No account-level connection has been added yet. Add and activate one here before starting an investigation.</p> : connections.map((item) => <div key={item.id} className="flex items-center justify-between gap-3 rounded-lg border border-line px-4 py-3"><div className="min-w-0"><p className="truncate font-semibold">{item.name}</p><p className="truncate text-xs text-muted">{item.connection_type === "wazuh" ? "Wazuh Indexer" : "Elasticsearch"} · {item.url}</p></div><div className="flex shrink-0 items-center gap-2">{settings?.default_connection_id === item.id && <span className="rounded-full bg-primary/10 px-2 py-1 text-xs font-semibold text-primary">In use</span>}<button type="button" onClick={() => act("connect", item)} aria-label={`Connect ${item.name}`} title="Connect" className="rounded-md p-2 text-primary hover:bg-primary/10"><Power size={17} /></button><button type="button" onClick={() => act("edit", item)} aria-label={`Edit ${item.name}`} title="Edit" className="rounded-md p-2 text-muted hover:bg-primary/10 hover:text-primary"><Pencil size={17} /></button></div></div>)}</div></section><section className="border-t border-line pt-7"><h3 className="text-base font-semibold">Add or edit SIEM connection</h3><p className="mt-1 text-xs text-muted">When editing, enter a password or API key again so the updated connection can be verified.</p><div className="mt-5 grid gap-5 md:grid-cols-2"><Field label="Connection type"><select className={inputClass} value={connection.connection_type} onChange={(event) => update("connection_type", event.target.value as ConnectionDraft["connection_type"])}><option value="wazuh">Wazuh Indexer</option><option value="elastic">Elasticsearch</option></select></Field><Field label="Connection name"><input className={inputClass} value={connection.name} onChange={(event) => update("name", event.target.value)} /></Field><Field label="Connection URL"><input className={inputClass} value={connection.url} onChange={(event) => update("url", event.target.value)} placeholder="https://127.0.0.1:9200" /></Field><Field label="Authentication method"><select className={inputClass} value={useApiKey ? "api-key" : "basic"} onChange={(event) => { const next = event.target.value === "api-key"; onUseApiKey(next); if (next) update("password", ""); else update("api_key", ""); }}><option value="basic">Username and password</option><option value="api-key">API key</option></select></Field>{useApiKey ? <Field label="API key"><input className={inputClass} type="password" value={connection.api_key} onChange={(event) => update("api_key", event.target.value)} /></Field> : <><Field label="Username"><input className={inputClass} value={connection.username} onChange={(event) => update("username", event.target.value)} /></Field><Field label="Password"><input className={inputClass} type="password" value={connection.password} onChange={(event) => update("password", event.target.value)} /></Field></>}<label className="flex items-center gap-3 self-end rounded-lg border border-line px-3 py-3 text-sm font-semibold text-ink"><input type="checkbox" checked={connection.verify_ssl} onChange={(event) => update("verify_ssl", event.target.checked)} />Verify TLS certificate</label></div><div className="mt-6 flex flex-wrap justify-end gap-3"><Button variant="secondary" onClick={onTest} disabled={isSaving || !connection.url}>Test connection</Button><Button onClick={onSave} disabled={isSaving || !connection.url || !connection.name}>Save and use connection</Button></div></section></div>; }

function IntelligenceSettings({ settings, geminiKey, onGeminiKey, onSettings, onSave, isSaving }: { settings?: WorkspaceSettings; geminiKey: string; onGeminiKey: (value: string) => void; onSettings: (value: WorkspaceSettings) => void; onSave: () => Promise<void>; isSaving: boolean }) { if (!settings) return <p className="text-muted">Loading intelligence settings…</p>; return <div><div className="flex items-center gap-2"><Bot size={19} className="text-primary" /><h3 className="text-base font-semibold">Gemini configuration</h3></div><p className="mt-2 text-sm leading-6 text-muted">Use your own Gemini API key for this account. The key is encrypted at rest and is only decrypted when an investigation runs.</p><div className="mt-6 grid gap-5 md:grid-cols-2"><Field label="Gemini API key"><input className={inputClass} type="password" value={geminiKey} onChange={(event) => onGeminiKey(event.target.value)} placeholder={settings.has_gemini_api_key ? "A key is already saved" : "AIza…"} /></Field><Field label="Model"><input className={inputClass} value={settings.model_name ?? "gemini-3.5-flash"} onChange={(event) => onSettings({ ...settings, model_name: event.target.value })} /></Field><Field label="Temperature"><input className={inputClass} type="number" min="0" max="2" step="0.1" value={settings.temperature ?? 0.1} onChange={(event) => onSettings({ ...settings, temperature: Number(event.target.value) })} /></Field></div><div className="mt-6 flex justify-end"><Button onClick={onSave} disabled={isSaving}>Save intelligence settings</Button></div></div>; }

function PreferencesSettings({ settings, onSettings, onSave, isSaving }: { settings?: WorkspaceSettings; onSettings: (value: WorkspaceSettings) => void; onSave: () => Promise<void>; isSaving: boolean }) { if (!settings) return <p className="text-muted">Loading preferences…</p>; return <div><h3 className="text-base font-semibold">User preferences</h3><p className="mt-2 text-sm leading-6 text-muted">More personalisation controls will be introduced in a later implementation. Your timezone preference is available now.</p><div className="mt-6 max-w-sm"><Field label="Timezone"><input className={inputClass} value={settings.timezone} onChange={(event) => onSettings({ ...settings, timezone: event.target.value })} placeholder="Asia/Kolkata" /></Field></div><div className="mt-6 flex justify-end"><Button onClick={onSave} disabled={isSaving}>Save preference</Button></div></div>; }
