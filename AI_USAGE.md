# AI usage

Codex was used as a development and review assistant throughout the assignment. I used it to review the requirements, refine the experimental approach, implement and execute audit and capacity-analysis scripts, and draft findings based on the generated results. I independently reviewed the experimental assumptions, checked the outputs against the supplied inputs, and revised conclusions where the evidence did not support the initial hypotheses.

During planning, AI initially treated reproduction of the published GPT-2 baseline as a hard gate and proposed an overly simplistic sample-alignment check. I retained the unchanged starter output as the control and inspected all sample rows rather than relying on that assumption. AI also suggested FLORES+ before its file-access conditions had been verified. I checked the available data sources, used the official FLORES-200 archive after confirming access, and recorded its checksum for reproducibility.

Another incorrect AI-generated expectation was that the code-point ratio would diverge substantially from the paired ratio for Hindi. The actual aligned evaluation produced 7.45 and 7.44, respectively. I retained the measured result rather than forcing the analysis to match the expected explanation, and used Kannada to illustrate the larger denominator effect.

The product recommendation and FP8 proposal remain hypotheses supported by planning calculations, not deployment results. No native-speaker review judgments or FP8 deployment measurements were conducted, and these limitations are reflected in the findings.
