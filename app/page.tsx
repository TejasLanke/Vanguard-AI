import { redirect } from "next/navigation";
export interface HomePageProps { }
export default function HomePage(_: HomePageProps) { redirect("/login"); }
