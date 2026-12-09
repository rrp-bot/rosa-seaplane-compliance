// Level 1: required metadata shared by every check.
check!:        string
target!:       string
collected_at!: string

// Level 2: optional metadata with a shared meaning.
target_type?: string

// Event checks use one UTC-day, half-open window. Keeping the condition here makes
// covers_date and window mandatory together for those checks.
if check == "changes-deployed" || check == "long-term-key-use" || check == "merges-approved" {
	covers_date!: string
	window!:      #UtcWindow
}

// Level 3: reusable evidence structures. The collection contract is intentionally open so
// each collector can add check-specific counts and diagnostics while retaining these fields.
#UtcWindow: {
	start!: string
	end!:   string
}

#CollectionMetadata: {
	// False means the collector could not establish complete coverage; the policy decides
	// whether that makes this check incomplete.
	complete!:     bool
	source!:       string
	generated_at!: string
	...
}
