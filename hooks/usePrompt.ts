"use client";
import { useState } from "react";
export function usePrompt() { const [value, setValue] = useState(""); return { value, setValue, clear: () => setValue(""), submit: () => setValue("") }; }
