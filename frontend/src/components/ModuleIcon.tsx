type ModuleIconName = "calorie" | "nutrition" | "diet";

export default function ModuleIcon({ name }: { name: ModuleIconName }) {
    return <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        {name === "calorie" && <><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="1" fill="currentColor" stroke="none"/></>}
        {name === "nutrition" && <><path d="M12 8c-2.1-2-6.5-1.6-7.8 2.3-1.5 4.5 1.4 10.2 4.7 10.2 1.1 0 2-.5 3.1-.5s2 .5 3.1.5c3.3 0 6.2-5.7 4.7-10.2C18.5 6.4 14.1 6 12 8Z"/><path d="M12 8c0-2.4 1.1-4.3 3-5"/><path d="M12 7c-1.4-2.3-3.4-2.7-5-2.5"/></>}
        {name === "diet" && <><rect x="5" y="4" width="14" height="16" rx="2"/><path d="M9 4.5h6M9 10h6M9 14h4"/><path d="m15 16 1.5 1.5L19 15"/></>}
    </svg>;
}
