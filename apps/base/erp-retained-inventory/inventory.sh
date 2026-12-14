set -eu
# FD 3 streams metadata/hashes; stdout inside the substitution is failure-only.
exec 3>&1
for root in /inventory/sites /inventory/db-a /inventory/db-b; do
  test -d "$root"
  # Secret-bearing site/common configuration receives stat metadata only; never hash/read it.
  # Do not follow symlinks, print contents, or start a database process.
  # Batched -exec propagates child-shell exit failures through find.
  failures=$(find "$root" -xdev -maxdepth 3 -type f -exec sh -c '
    for file do
      stat -c "%n|%s|%Y|%u|%g|%a" "$file" >&3 || printf "%s\n" STAT_FAILED
      case "${file##*/}" in
        apps.txt|mariadb_upgrade_info|mysql_upgrade_info|xtrabackup_checkpoints)
          sha256sum "$file" >&3 || printf "%s\n" HASH_FAILED ;;
      esac
    done
  ' inventory-file '{}' +) || { printf '%s\n' INVENTORY_TRAVERSAL_OR_CHILD_FAILED >&2; exit 1; }
  if [ -n "$failures" ]; then
    printf '%s\n' INVENTORY_FILE_FAILED >&2
    exit 1
  fi
done
printf '%s\n' INVENTORY_COMPLETE
