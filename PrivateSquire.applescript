-- Arrastra audios o videos encima del ícono. Deja un .txt al lado de cada uno y lo abre.
on open archivos
	set cmd to quoted form of (POSIX path of (path to home folder) & ".local/bin/transcribir")
	repeat with f in archivos
		set ruta to POSIX path of f
		display notification (name of (info for f)) with title "Transcribiendo..."
		try
			do shell script cmd & " " & quoted form of ruta
			set txt to (do shell script "p=" & quoted form of ruta & "; echo \"${p%.*}.txt\"")
			do shell script "open " & quoted form of txt
		on error e
			display dialog "No pude transcribir " & ruta & return & return & e buttons {"OK"}
		end try
	end repeat
end open

-- Doble clic: abre la interfaz en el navegador (queda corriendo en segundo plano)
on run
	set squire to quoted form of (POSIX path of (path to home folder) & ".local/bin/squire")
	do shell script "nohup " & squire & " >/dev/null 2>&1 &"
end run
