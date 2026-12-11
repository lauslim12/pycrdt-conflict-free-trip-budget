import Mark from "markdown-it-mark";

// So I can use the `==highlight==` syntax in my slides
export default {
	slidev: {
		markdown: {
			markdownSetup(md) {
				md.use(Mark);
			},
		},
	},
};
