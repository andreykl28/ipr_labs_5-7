{{- define "postgres-infra.fullname" -}}
{{- printf "%s-%s" .Values.environment .Values.database.name | trunc 63 | trimSuffix "-" }}
{{- end }}