# Synthetic benchmark audit of 38 `high` cases assigned to `low`

## Scope and reproduced result

The synthetic benchmark was rerun at [commit `2335752`](https://github.com/Alfredo-Martin-Gil/clinical-nlp-triage-open-source/commit/2335752f93aa5cf116aff257e6b78484de5d2b4a). Of 180 synthetic notes, 84 carried the project-assigned reference label `high`. The engine assigned 38 of those 84 notes (45.2%) to its internal `low` band. All 38 produced zero lexicon matches.

The audit records the wording in each note, the observed coverage gap, and the rationale or open questions for reviewing the assigned reference label. These are exploratory findings about the synthetic benchmark. Reference-label adjudication remains pending.

## Case-level review

All rows have reference label `high`, engine output `low`, and zero lexicon matches. Entity names and note text follow the source CSV.

| ID | Entity | Original note | Lexicon coverage observation | Reference-label review |
|---|---|---|---|---|
| 1 | `syncope` | Patient collapsed while walking upstairs | The lexicon uses exertional syncope. | Record collapse during exertion. Loss of consciousness is unspecified. Clarify whether exertional collapse alone qualifies for high. |
| 4 | `syncope` | Unwitnessed syncope no warning signs | The lexicon uses syncope without prodrome. | Clarify whether the criterion is the absence of warning signs, the unwitnessed event, or both. |
| 7 | `syncope` | Syncope with chest pain | The order of the findings is reversed in chest pain with syncope. | Record the two findings together as the proposed basis. |
| 24 | `chest_pain` | Chest discomfort with sweating | Diaphoresis does not match sweating. | Document whether the combination supports high. |
| 26 | `chest_pain` | Crushing chest pain | Entries describe other features, including ongoing central pain and radiation. | Clarify whether the crushing quality alone qualifies for high. |
| 39 | `chest_pain` | Chest pain at rest | The lexicon lacks chest pain at rest. | Clarify how the benchmark treats pain at rest when duration and associated findings are unspecified. |
| 50 | `dyspnea` | Severe respiratory distress | Severe shortness of breath is a related expression. | Record that the note states severity without describing the underlying observations. |
| 66 | `sepsis` | Altered mental status | Confusion and confused do not match the wording. | Document the rationale for the sepsis entity separately from the basis for high. |
| 71 | `sepsis` | Sepsis in elderly | The lexicon lacks sepsis as a term. | Record the named diagnosis as the textual basis. Supporting findings are unspecified. |
| 86 | `abdominal_pain` | Sharp right lower quadrant pain | The lexicon lacks the described location and pain quality. | Clarify whether location and quality alone qualify for high. |
| 89 | `abdominal_pain` | Diffuse abdominal tenderness | Guarding and severe diffuse abdominal pain describe different findings. | Document the criterion for diffuse tenderness. |
| 92 | `abdominal_pain` | Severe localized pain | The distribution differs from severe diffuse abdominal pain. | The entity supplies abdominal context. The note leaves the site unspecified. |
| 96 | `abdominal_pain` | Abdominal pain pregnant patient | The lexicon lacks the combination of abdominal pain and pregnancy. | Clarify whether the combination alone qualifies for high. |
| 101 | `stroke` | Sudden right arm weakness | The note names the limb and side. The lexicon uses unilateral weakness and focal weakness. | Record sudden onset and unilateral location as explicit findings. |
| 111 | `stroke` | Sudden severe headache | The lexicon lacks this combination of onset and severity. | Review the rationale for high and the rationale for the stroke entity separately. |
| 112 | `stroke` | Facial asymmetry | Facial droop describes a more specific finding. | Clarify whether the asymmetry is new and whether the case intends facial droop. |
| 118 | `stroke` | Left leg weakness | The note names the limb and side without using the lexicon's wording. | Record the explicit laterality and unspecified onset. |
| 121 | `allergic_reaction` | Hives and facial swelling after peanuts | The lexicon lacks both findings and their relationship to the exposure. | Specify which elements support the assigned label. |
| 122 | `allergic_reaction` | Throat tightness after medication | The lexicon lacks throat tightness and the exposure relationship. | Record the reported symptom and its timing relative to the medication. |
| 125 | `allergic_reaction` | Lip swelling and difficulty breathing | The lexicon lacks lip swelling, and its respiratory terms do not match difficulty breathing. | Record the swelling and respiratory symptom together. |
| 127 | `allergic_reaction` | Diffuse urticaria with vomiting | The lexicon lacks the urticaria expression and the combination. Persistent vomiting requires different wording. | Record the skin and gastrointestinal findings. Persistence is unspecified. |
| 130 | `allergic_reaction` | Anaphylaxis after bee sting | The lexicon lacks anaphylaxis. | Record the named diagnosis as the textual basis. Supporting signs are unspecified. |
| 131 | `allergic_reaction` | Swollen tongue | The lexicon lacks swollen tongue. | Clarify whether the site of swelling alone qualifies for high. |
| 134 | `allergic_reaction` | Hives with wheezing | The lexicon lacks both expressions. | Record the skin and respiratory findings together. |
| 137 | `allergic_reaction` | Angioedema | The lexicon lacks angioedema. | Record the named condition. Location, progression, and associated findings are unspecified. |
| 142 | `altered_mental_status` | Unresponsive patient | The lexicon lacks unresponsive. | Record the level of responsiveness described. The cause is unspecified. |
| 147 | `altered_mental_status` | Obtunded patient | The lexicon lacks obtunded. | Clarify how the descriptor maps to the benchmark label when responses to stimuli are unspecified. |
| 148 | `altered_mental_status` | Altered mental status after head trauma | The lexicon lacks the wording and its traumatic context. | Record the mental-status change and preceding trauma together. |
| 150 | `altered_mental_status` | Delirium | The lexicon lacks delirium. Other entries use different terms for confusion. | Record the named syndrome. Onset and baseline status are unspecified. |
| 154 | `altered_mental_status` | Altered mental status and vomiting | The lexicon lacks the mental-status wording and the combined presentation. | Clarify whether the label depends on one finding or both. |
| 157 | `altered_mental_status` | Unarousable | The lexicon lacks unarousable. | Record the stated inability to rouse the patient. The stimulus and cause are unspecified. |
| 160 | `altered_mental_status` | Altered mental status with seizure | Seizure at onset specifies a temporal relationship the note leaves open. | Clarify the timing of the seizure in relation to the mental-status change. |
| 164 | `back_pain` | Back pain with urinary retention | The lexicon lacks urinary retention and the combined presentation. | Record the two findings together as the proposed basis. |
| 167 | `back_pain` | Severe back pain sudden onset | The lexicon lacks the combination of location, severity, and onset. | Specify which features support the assigned label. |
| 168 | `back_pain` | Back pain with weakness in legs | The note describes the location of weakness without using focal weakness or unilateral weakness. | Record both findings and clarify whether the criterion requires onset information. |
| 171 | `back_pain` | Back pain with weight loss | The lexicon lacks weight loss and the combined presentation. | Clarify whether timing and unintentional weight loss are required by the criterion. |
| 175 | `back_pain` | Back pain and incontinence | The lexicon lacks incontinence and the combined presentation. | Clarify the type and onset of incontinence if either is required by the criterion. |
| 178 | `back_pain` | Back pain with history of cancer | The lexicon lacks the combination of back pain and cancer history. | Record the history as stated. Current cancer status is unspecified. |

## Implications for the next experiment

Test phrase detection and band assignment separately. Case 7 can test whether a change recognises the same findings in a different order. Case 130 can test whether a new lexicon entry detects an explicitly named diagnosis. If either change produces one match, the current scoring rule assigns `intermediate`. A test of phrase detection should therefore check the matched term and the match count. A separate scoring test should check whether the intended band follows from those inputs.

Document the reference-label rationale before using these cases to compare scoring changes. Preserve the original labels so subsequent analyses can trace any revisions to the reference criteria.

[Source notes](https://github.com/Alfredo-Martin-Gil/clinical-nlp-triage-open-source/blob/2335752f93aa5cf116aff257e6b78484de5d2b4a/data/notes_synthetic.csv) · [Lexicon](https://github.com/Alfredo-Martin-Gil/clinical-nlp-triage-open-source/blob/2335752f93aa5cf116aff257e6b78484de5d2b4a/data/lexicon_redflags.csv) · [Scoring rule](https://github.com/Alfredo-Martin-Gil/clinical-nlp-triage-open-source/blob/2335752f93aa5cf116aff257e6b78484de5d2b4a/src/triage/scoring.py)
