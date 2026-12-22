#!/usr/bin/env bash
set -euo pipefail
here=$(CDPATH='' cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
before_options=$SHELLOPTS:$BASHOPTS
# shellcheck source=tests/install/harness.bash
source "$here/install/harness.bash"
# shellcheck source=tests/install/selection.bash
source "$here/install/selection.bash"
# shellcheck source=tests/install/registration.bash
source "$here/install/registration.bash"
# shellcheck source=tests/install/staging.bash
source "$here/install/staging.bash"
[[ $before_options == "$SHELLOPTS:$BASHOPTS" ]] || fail "sourcing installer tests changed shell options"
test_auto_detects_only_present_hosts
test_all_fails_before_mutation
test_none_skips_host_clis
test_double_run_is_idempotent
test_replace_stale_marketplace
test_dry_run_mutates_nothing
test_grok_preserves_shared_repository
test_uninstall_removes_only_this_repo
test_invalid_flags_exit_2
test_agy_validate_strict
test_positional_alias
test_help_and_other_directory
test_repeatable_host
test_stage_failure_leaves_current
test_old_bash_is_refused
test_just_install_delegates
printf '%s\n' "all installer tests passed"
