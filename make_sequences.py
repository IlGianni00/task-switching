import random   # per mescolare e scegliere a caso
import os                       # per creare le cartelle
from openpyxl import Workbook   # per scrivere file Excel

DIGITS = [1, 2, 3, 4, 6, 7, 8, 9]   # senza il 5: non è né minore né maggiore di 5

def correct_key(digit, rule):
    """Dice il tasto giusto per una cifra, secondo la regola."""
    if rule == 'parity':                       # regola pari/dispari
        return 'f' if digit % 2 == 1 else 'j'  # dispari = f, pari = j
    else:                                      # regola minore/maggiore di 5
        return 'f' if digit < 5 else 'j'       # minore = f, maggiore = j

def is_congruent(digit):
    """Vero se le due regole chiedono lo stesso tasto."""
    return correct_key(digit, 'parity') == correct_key(digit, 'magnitude')
    
def make_rules(n_switch, n_repeat):
    """Crea la sequenza di regole per un blocco misto."""
    transitions = ['switch'] * n_switch + ['repeat'] * n_repeat   # tutti i cambi e le ripetizioni
    random.shuffle(transitions)                                   # in ordine casuale
    rule = random.choice(['parity', 'magnitude'])                 # regola del primo trial, a caso
    rules = [rule]
    for t in transitions:
        if t == 'switch':                                         # cambio: passa all'altra regola
            rule = 'magnitude' if rule == 'parity' else 'parity'
        rules.append(rule)                                        # ripetizione: resta uguale
    return rules, ['first'] + transitions
    
def make_balanced_rules():
    """Rifà la sequenza finché le ripetizioni sono 16 per regola."""
    while True:                                          # riprova finché va bene
        rules, transitions = make_rules(32, 32)
        parity_repeats = 0
        for rule, transition in zip(rules, transitions): # scorre le due liste insieme
            if rule == 'parity' and transition == 'repeat':
                parity_repeats += 1
        if parity_repeats == 16:                         # bilanciata: la tengo
            return rules, transitions

def make_mixed_block():
    """Crea un blocco misto di 65 trial."""
    rules, transitions = make_balanced_rules()
    while True:
        decks = {}                                       # un mazzo di cifre per ogni combinazione
        for rule in ['parity', 'magnitude']:
            for transition in ['switch', 'repeat']:
                deck = DIGITS * 2                        # ogni cifra due volte = 16 carte
                random.shuffle(deck)
                decks[rule, transition] = deck
        digits = [random.choice(DIGITS)]                 # primo trial: cifra a caso
        for rule, transition in zip(rules[1:], transitions[1:]):
            digits.append(decks[rule, transition].pop()) # pesca una carta dal mazzo giusto
        if all(a != b for a, b in zip(digits, digits[1:])):  # mai due cifre uguali di fila
            return rules, transitions, digits

def make_simple_block(rule, copies):
    """Blocco con una sola regola: ogni cifra compare 'copies' volte."""
    while True:
        digits = DIGITS * copies
        random.shuffle(digits)
        if all(a != b for a, b in zip(digits, digits[1:])):   # mai due uguali di fila
            n = len(digits)
            return [rule] * n, ['single'] * n, digits

def make_mixed_practice():
    """Pratica mista: 17 trial, senza bilanciare le cifre."""
    rules, transitions = make_rules(8, 8)
    digits = [random.choice(DIGITS)]
    while len(digits) < len(rules):
        digit = random.choice(DIGITS)
        if digit != digits[-1]:            # diversa dalla cifra precedente
            digits.append(digit)
    return rules, transitions, digits

def save_block(block, filename):
    """Salva un blocco in un file Excel, una riga per trial."""
    rules, transitions, digits = block
    book = Workbook()
    sheet = book.active
    sheet.append(['digit', 'rule', 'transition', 'congruent', 'corrAns', 'cueColor', 'cueOri'])
    for rule, transition, digit in zip(rules, transitions, digits):
        color = 'dodgerblue' if rule == 'parity' else 'orange'   # colore della cornice
        ori = 0 if rule == 'parity' else 45                      # quadrato ruotato di 45 = rombo
        sheet.append([digit, rule, transition, int(is_congruent(digit)),
                      correct_key(digit, rule), color, ori])
    book.save(filename)

# --- CREA I FILE ---
here = os.path.dirname(os.path.abspath(__file__))    # la cartella di questo script
for version in range(1, 11):                         # versioni da 1 a 10
    random.seed(version)                             # stessa versione = stessa sequenza
    folder = os.path.join(here, 'sequences', str(version))
    os.makedirs(folder, exist_ok=True)               # crea la cartella, se manca
    save_block(make_simple_block('parity', 2), os.path.join(folder, 'practice_parity.xlsx'))
    save_block(make_simple_block('magnitude', 2), os.path.join(folder, 'practice_magnitude.xlsx'))
    save_block(make_mixed_practice(), os.path.join(folder, 'practice_mixed.xlsx'))
    save_block(make_simple_block('parity', 4), os.path.join(folder, 'single_parity.xlsx'))
    save_block(make_simple_block('magnitude', 4), os.path.join(folder, 'single_magnitude.xlsx'))
    save_block(make_mixed_block(), os.path.join(folder, 'mixed_1.xlsx'))
    save_block(make_mixed_block(), os.path.join(folder, 'mixed_2.xlsx'))
    print('versione', version, 'creata')