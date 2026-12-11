import AxeBuilder from "@axe-core/playwright";
import { chromium } from "playwright";

// Every axe rule from WCAG 2.0 to 2.2 up to AAA, plus best practices and the experimental ones
const tags = ["wcag2a", "wcag2aa", "wcag2aaa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice", "experimental"];
const colorSchemes: ("light" | "dark")[] = ["light", "dark"];
const url = "http://localhost:3000";

try {
	await fetch(url);
} catch {
	console.error(`Slidev isn't running on ${url}, start it with pnpm dev first`);
	process.exit(1);
}

const browser = await chromium.launch();
let failures = 0;

for (const colorScheme of colorSchemes) {
	const context = await browser.newContext({ viewport: { width: 1280, height: 720 }, colorScheme, reducedMotion: "reduce" });
	const page = await context.newPage();
	await page.goto(`${url}/1`);

	const label = await page.getAttribute('[data-slidev-no="1"][aria-label]', "aria-label");
	const match = label?.match(/of (\d+)/);
	if (!match) {
		throw new Error(`Couldn't count the slides from "${label}"`);
	}

	const total = Number(match[1]);
	console.log(`\nChecking ${total} slides in ${colorScheme} mode`);

	for (let no = 1; no <= total; no++) {
		await page.goto(`${url}/${no}?clicks=999`);
		const slide = page.locator(`[data-slidev-no="${no}"]`);
		await slide.locator(".slidev-layout").waitFor();

		const results = await new AxeBuilder({ page })
			.withTags(tags)
			.disableRules(["region"]) // slidev doesn't put the slides in a <main>, and that's not something a deck can change

			// Slidev's own toolbar and dialogs aren't part of the deck
			.exclude("#app > :not(#page-root)")
			.exclude("#slide-container > :not(#slide-content)")
			.analyze();

		if (results.violations.length > 0) {
			console.log(`\n✗ ${await slide.getAttribute("aria-label")} (${colorScheme})`);
		}
	
		for (const violation of results.violations) {
			failures++;
			console.log(`  ${violation.id} [${violation.impact}]: ${violation.help}`);
			console.log(`  ${violation.helpUrl}`);
			for (const node of violation.nodes) {
				console.log(`  - ${node.target.join(" ")}`);
			}
		}
	}

	await context.close();
}

await browser.close();

if (failures > 0) {
	console.log(`\n${failures} violation(s) found`);
	process.exitCode = 1;
} else {
	console.log("\nNo violations in light or dark mode");
}
