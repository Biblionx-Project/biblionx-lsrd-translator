import sys

from nlp_engine import LSRDNlpEngine
from translator import LSRDTranslator

def run_cli_translator():
    if not sys.stdin.isatty():  # piped input/output: force UTF-8 on Windows
        sys.stdin.reconfigure(encoding='utf-8')
        sys.stdout.reconfigure(encoding='utf-8')
    print("=" * 70)
    print("      BIBLIONX - MOTOR DE TRADUCCIÓN A LENGUA DE SEÑAS DOMINICANA (LSRD)")
    print("=" * 70)
    print("Escribe una oración en español para traducirla a LSRD (o escribe 'salir'):\n")

    nlp = LSRDNlpEngine()
    translator = LSRDTranslator()

    while True:
        try:
            try:
                texto = input("Español > ").strip()
            except EOFError:
                break
            if not texto:
                continue
            if texto.lower() in ['salir', 'exit', 'quit']:
                print("¡Hasta luego!")
                break

            nlp_res = nlp.process(texto)
            sequence = translator.translate_sequence(nlp_res['secuencia_lsrd'])  # carries phrase/morphology hints

            print("\n--- RESULTADO DE LA TRADUCCIÓN A LSRD ---")
            print(f"Oración original:      \"{texto}\"")
            print(f"Secuencia gramatical:  {nlp_res['secuencia_lsrd']}")
            print(f"Total de señas:        {len(sequence)}\n")

            print("SECUENCIA DE SEÑAS EN ORDEN:")
            for idx, item in enumerate(sequence, 1):
                if item.get('es_deletreo'):
                    tipo = f"(Deletreo de '{item['letra']}')"
                else:
                    method = item.get('match_method', 'exact')
                    method_label = {
                        'exact': 'exacta',
                        'number': 'exacta',
                        'phrase': 'por frase',
                        'morphology': 'morfológica',
                        'synonym': 'sinónimo',
                        'curated_synonym': 'sinónimo',
                        'fuzzy': 'aproximada',
                        'ai': 'con IA',
                        'fingerspelling': 'por deletreo',
                    }.get(method, 'no especificada')
                    tipo = f"(Seña: coincidencia {method_label})"
                desc = item.get('descripcion_sena') or item.get('definicion_es', '')[:60]
                print(f"  {idx:02d}. {item['palabra_es']:<20} {tipo:<32} | confianza {item.get('confidence', 0):.2f} | Página {item.get('pagina', 'N/D')}")
                print(f"      - Movimiento: {desc}")
                print(f"      - Imagen:     {item.get('ruta_imagen')}\n")

        except KeyboardInterrupt:
            print("\nOperación cancelada.")
            break
        except Exception as e:
            print(f"Error al procesar la traducción: {e}")

if __name__ == "__main__":
    run_cli_translator()
