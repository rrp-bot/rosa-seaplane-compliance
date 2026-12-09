// Shape of the evidence no-long-term-keys is evaluated against: the credentials
// each principal holds in one target (an AWS account today), as collected by
// collect. Matches fixtures/.
//
// Only machine credentials are recorded (access keys, tokens). Passwords and MFA
// belong to people and are out of scope for this control.
check!:      "no-long-term-keys"
// False when the inventory could not be read in full. Zero principals with complete
// coverage is valid evidence of no long-term credentials.
collection!: #CollectionMetadata
principals!: [...{
	principal_type!: string
	name!:           string
	credentials!: [...{
		credential_type!: string
		long_term!:       bool
		active!:          bool
	}]
}]
