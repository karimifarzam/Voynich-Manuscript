from atlas import *
from reportlab.lib.utils import ImageReader
import pymupdf as fitz,io
from xml.sax.saxutils import escape
S={}
with (R/'sources.tsv').open() as f:
 for row in csv.reader(f,delimiter='\t'):
  k,title,kind,date,url=row
  S[k]=(title,kind,date,url)
with (OUT/'source-guide.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['source_or_description','publication_type','date_or_version','url']);w.writerows(S.values())
doc=fitz.open(SCAN)
c=canvas.Canvas(str(OUT/'voynich-study.pdf'),pagesize=A4,pageCompression=1)
c.setTitle('Reading the Voynich Manuscript • Evidence and decipherment through November 2026')
c.setAuthor('Codex research analysis')
pno=0;y=0;x=44;width=W-88
def page(title,section):
 global y,pno
 if pno:
  assert y>40, (pno,y)
  foot();c.showPage()
 pno+=1;c.bookmarkPage('p'+str(pno));c.addOutlineEntry(title,'p'+str(pno),0,False)
 tx(c,x,H-42,'BEINECKE MS 408     /     '+section.upper(),font='B',size=8,color=green)
 y=para(c,x,H-61,width,escape(title),23,31,'T')-12;rule(c,x,y,W-x,y);y-=16
def foot():
 rule(c,x,37,W-x,37)
 tx(c,x,23,'Voynich Manuscript   /   Research through November 30, 2026',size=7.8,color=ash)
 c.setFont('S',8);c.drawRightString(W-x,23,str(pno))
def head(s):
 global y
 y=para(c,x,y,width,escape(s),12.5,17,'B',green)-4
def body(s):
 global y
 y=para(c,x,y,width,s,10,15.0)-9
def brief(s):
 global y
 y=para(c,x,y,width,s,9.3,13.8)-7
def refs(*pairs):
 global y
 ss='   ·   '.join(link(S[k][-1],n) for k,n in pairs)
 y=para(c,x,y,width,ss,8.4,12,'S',ash)-12
def span(s,t,*pairs):
 head(s);body(t)
 if pairs:refs(*pairs)
def photo(ids,labels,height):
 global y
 gap=12;cw=(width-gap*(len(ids)-1))/len(ids)
 for k,(idx,lab) in enumerate(zip(ids,labels)):
  i=doc[idx-1].get_images()[0][0]; image=Image.open(io.BytesIO(doc.extract_image(i)['image']));image.thumbnail((800,800)); buf=io.BytesIO(); image.convert('RGB').save(buf,'JPEG',quality=86); buf.seek(0)
  aw,ah=image.size;a=min(cw/aw,height/ah);xx=x+k*(cw+gap)
  c.setFillColor(HexColor('#F0F1EC'));c.rect(xx,y-height,cw,height,fill=1,stroke=0)
  c.drawImage(ImageReader(buf),xx+(cw-aw*a)/2,y-height+(height-ah*a)/2,width=aw*a,height=ah*a)
  para(c,xx,y-height-5,cw,escape(lab),8.4,11,'S',ash)
 y-=height+37
def choices(rows):
 global y
 for name,desc in rows:
  xa=x+118
  a=para(c,x,y,109,escape(name),9.1,13,'B',green)
  b=para(c,xa,y,width-118,desc,9.6,14.1)
  y=min(a,b)-6;rule(c,x,y,W-x,y);y-=8
def final():
 assert y>40,(pno,y)
 foot();c.save()

page('Reading the Voynich Manuscript','Research dossier')
body('The most defensible reading is of a book organized around plants, an astronomical and zodiacal cycle, figures in connected pools, collections of plant parts, and short entries. The writing changes with that organization. I found no independently reproducible key to a word or continuous passage of the main script through November 30, 2026.')
photo([36,127,158],['f18v  ·  Whole plant','f70v2  ·  Pisces','ff85–86  ·  Rosettes foldout'],145)
head('Where the evidence is strongest')
body('A later reader wrote recognizable month names on the zodiac diagrams. A watercourse connects two leaves now separated in the binding. A plant with an unusual hooked root reappears as a labeled fragment. Each identifies a relationship we can check on the parchment. Of these three examples, the later month annotations give us known words.')
head('Two tests of that reading')
body('Within one scribal hand and one statistical variety, paragraph vocabulary distinguishes some herbal and pharmaceutical leaves even when a whole gathering is withheld. Yet none of five labeled fragments with close visual matches repeats its label in the corresponding whole-plant passage. The sections have identifiable patterns of writing while individual meanings remain open.')
head('How to use this study')
body('Pages 2–5 cover the physical book, ownership and decipherment history. Pages 6–7 assess dated 2026 research and commentary. Pages 8–11 apply the evidence to specific folios, report the tests and explain their limits. The accompanying illustrated atlas gives every scan its own observation. The CSV register links each one to the supplied PDF and Yale. Two plates at the end of the atlas show the unfolded Cancer panel and the recurring hooked root.')
refs(('yale','Yale catalogue'),('archive','Supplied facsimile'),('folios','Folio index'),('iv','Transcriptions'))

page('What survives on the parchment','Codicology')
span('The object','The Beinecke Rare Book and Manuscript Library holds the manuscript as MS 408. An ordinary leaf is about 22.5 × 16 cm. Leaves are gathered and folded, some several times. The later foliation reaches 116. Of these numbered leaves 102 survive, in 18 gatherings conventionally numbered 1–20. The gaps are f12, ff59–64, f74, ff91–92, ff97–98 and ff109–110. Quires 16 and 18 are missing entirely. “Folio 116” is therefore a reference to a leaf, not a count of the surviving leaves.',('yale','Yale dimensions and catalogue'),('descr','Collation and missing leaves'))
span('Material date and place','Radiocarbon measurements on parchment from ff8, 26, 47 and 68 give a combined calibrated interval of 1404–1438 with 95.4% probability. Protein analysis identified calfskin. Examination of the inks and colorants is compatible with medieval production. The radiocarbon interval dates the animal skins. There is no independent radiocarbon date for writing on them. A European origin is plausible from the book’s manufacture and imagery. A specific workshop, city and patron remain unidentified.',('c14','Hodgins, laboratory report'),('conserve','Conservation examination'),('materials','Yale on calfskin and dating'))
span('Handwriting and authorship','Lisa Fagin Davis distinguished five scribal hands from recurring letterforms and combinations of habits. This is evidence about who copied or inscribed the book. The same author could be copied by several people, and a scribe could compile several works. In March 2026 Torsten Timm challenged the division on the basis of overlapping forms and changes of register. The disagreement concerns the discrimination of hands. No individual scribe has been named from documentary evidence.',('davis','Davis’s palaeographical analysis'),('onehand','Timm’s March preprint'))
span('What a “page” means here','Recto (r) and verso (v) are the front and back of a leaf. A number after r or v can specify a foldout panel. One PDF scan may show several panels, while a single panel may be divided across two photographs. A quire is a gathering of folded sheets. The atlas follows the PDF’s 209 scans from cover to cover and the CSV preserves Yale’s labels alongside specialist panel names. The 227 panel records used for text analysis describe the same codex.',('yaleiiif','Yale image sequence'),('folios','Specialist panel conventions'),('spec','Text-location format'))

page('Who had the book?','Documented and proposed ownership')
choices([
('Before Prague','The original makers and earliest owners are unknown. Roger Bacon died in the thirteenth century, before the sampled parchment existed. The case for the manuscript having passed through John Dee also lacks a direct record.'),
('1599 · candidate','Imperial accounts record Rudolf II buying a group of alchemical manuscripts from Carl Widemann of Augsburg for 600 florins. No item identifies MS 408. Marci’s later account uses 600 ducats. The different currency and absent title matter.'),
('1608–1622 · inscription','An erased ownership inscription on f1r reads Jacobi à Tepenecz, referring to Jakub Horčický of Tepenec, a court pharmacist in Prague. The title dates from his ennoblement in 1608. He died in 1622. How the book reached him is unknown.'),
('By 1639 · letters','Georg Baresch had extracts sent to the Jesuit scholar Athanasius Kircher in Rome, probably by about 1637. Kircher’s March 1639 reply records his difficulty. Baresch’s letter of April 21 describes the plants and figures and proposes a medical purpose. He supplies an early eyewitness interpretation.'),
('1665 or 1666 · gift','Johannes Marcus Marci inherited the book from Baresch and sent it to Kircher with a letter dated August 19. The final year digit is disputed. Early 1666 correspondence favors 1665. Marci names an informant for the Rudolf purchase and Bacon attribution.'),
('1870s–1912 · collection','Jesuit records trace the Roman College collection to Villa Torlonia, Castel Gandolfo. Wilfrid Voynich acquired the manuscript in the 1912 dispersal near Rome. The traditional Villa Mondragone account and the precise handover site are less secure. There is a gap in item-level custody after Kircher.'),
('1930–1969 · estates','Probate research gives Ethel Voynich 60% and Anne Nill 40% on Wilfrid’s death. Ethel died in 1960 and her residuary beneficiary was Winifred Gaye. Nill, as co-owner and executor, sold to H. P. Kraus in 1961 for $24,500. Kraus gave the manuscript to Yale in 1969.')])
refs(('guzy','Guzy, imperial accounts'),('msi','f1r inscription'),('letters','Baresch and Marci letters'),('marci','Yale archive'),('potenza','Potenza, Jesuit collection'),('katz','Katz, probate records'))

page('What decipherers actually recovered','A history of claims and checks')
span('1921–1931  /  William Romaine Newbold','Newbold read microscopic marks in ink strokes as shorthand and rearranged the results into Latin attributed to Roger Bacon. John Manly showed how cracks and ambiguous strokes let a reader choose incompatible results. A scheme that can return different sentences from the same marks gives no independent way to pick one.',('manly','Manly’s 1931 critique'),('dimperio','D’Imperio’s historical survey'))
span('1940s–1970s  /  Friedman, Tiltman and Currier','William Friedman’s group collected transcriptions and investigated the script. His later conjecture of an artificial classificatory language yielded no decoding key. John Tiltman found common signs constrained to positions inside apparent words. Prescott Currier then distinguished two distributions now called A and B and documented differences at line boundaries. The word “language” in this context names a statistical variety. Later automatic clustering recovered a related split.',('dimperio','D’Imperio'),('currier','Currier’s presentation'),('hmm','Reddy and Knight'))
span('2014  /  Stephen Bax','Bax tried to work from proper names on star and plant pages, suggesting ten word readings and values for fourteen signs or clusters. The group of seven stars on f68r3 is a plausible candidate for the Pleiades. One must still decide whether the label identifies the stars, their constellation Taurus, a lunar station or something else. Several choices fit the picture before a sound is assigned. Plant identifications add a second layer of uncertainty.',('bax','Bax’s working paper'),('q09','f68r3 and competing identifications'))
span('2016  /  Bradley Hauer and Grzegorz Kondrak','Under a particular anagram-and-substitution model, Hebrew ranked first in one comparison on a 43-page Currier B sample. High identification or decipherment scores on artificially encrypted known texts evaluated the algorithm. The study did not recover independently checkable grammatical Voynich prose. Different assumptions about anagrams or affixes change the result.',('hauer','Transactions of the ACL paper'))
span('2019  /  Gerard Cheshire','Cheshire proposed “Proto-Romance” and proposed readings by assigning sounds and connecting words from Romance languages. Romance philologists challenged the lack of consistent historical sound correspondences and the chronology of the proposed ancestral language. Publication made the hypothesis inspectable. It did not demonstrate that another reader could translate an unseen passage with the same rules.',('cheshire','Cheshire’s proposal'),('critique','Göttingen philological critique'))

page('What could produce these patterns?','Language, encipherment and generated writing')
span('A linguistic basis','The manuscript has recurring tokens, local concentrations of particular forms and measurable differences across sections. Montemurro and Zanette found an especially strong lexical link between herbal and pharmaceutical material. Later topic models grouped pages along both pictorial and scribal lines. Bowern and Lindemann argued for a linguistic basis and surveyed the striking predictability within apparent words. These observations suggest where to look for related writing without identifying its referent.',('mont','Montemurro and Zanette, 2013'),('topic','Sterneck, Polish and Bowern'),('bow','Annual Review of Linguistics'))
span('A reversible cipher','A cipher can preserve an underlying linguistic text while transforming its statistics. It can turn one source letter into several written signs, produce predictable interiors, and still permit recovery by a reader with its key. Michael Greshko built a historically plausible, hand-operable system called Naibbe that converts Latin or Italian to Voynich-like output. Its reversibility is important. It leaves rare vocabulary, longer-range patterns and some line-position effects unexplained, and gives no key for the actual manuscript.',('naibbe','Naibbe, Cryptologia'),('art','Greshko interviewed in January 2026'))
span('A procedure that generates word-like forms','Rugg and Taylor used fragment tables and a grille to produce some frequency and length patterns. Timm and Schinner showed that copying and modifying previous tokens reproduces further patterns. In a separate comparison, Gaskell and Bowern asked 42 volunteers to invent writing. Several features used in linguistic arguments occurred in invented samples, too. Their samples were short, limiting what they could establish about a full codex.',('rugg','Grille experiment'),('timmold','Copy-and-modify experiment'),('gaskell','Human-generated comparison'))
span('What a genuine reading would have to explain','A proposed key should specify the transcription, units, permitted alternatives, reading order and transformation before the test page is selected. It should produce coherent connected material on unseen pages, predict forms near independently identifiable images, and do better than shuffled keys under the same rules. It must explain failures and the differences between A and B, labels and prose, and line openings and middles. These are ways of testing a reading. A linguistic source and an encipherment can coexist. Multiple processes could also have contributed to the surviving book.')

page('What changed in 2026','Papers and preprints · January to September')
span('January–May  /  Old headlines and a new test of A and B','Greshko’s Naibbe paper first appeared online November 26, 2025. It also has a 2026 print issue and was the subject of a January interview. In a different experiment, Parisel used glyph-pair proportions on 185 eligible folio sides. An unsupervised model favored two groups, and a separate supervised test predicted assigned Currier classes with 89.2% accuracy. The result depends on an EVA transcription and supports the statistical split. The names of any underlying languages remain unknown.',('naibbe','Journal publication'),('art','January coverage'),('parisel','Parisel, May revision'))
span('May–July  /  Reading the sheet as a unit','Layfield and Davis used vocabulary similarity to detect organization. Their July paper points to the strongest physical case in the book. Two painted streams on f78v continue across the fold to f81r, which belongs to the same sheet. Other leaves separate them in the current binding. They propose that individual folded sheets were prepared or read as units. This reopens the question of which pages to compare first. Visual continuity alone determines neither an entire sequence nor a sentence.',('dhq','May journal paper'),('sing','July journal paper'))
span('June–August  /  Tests that change the status of a claim','In a versioned technical note, Maranda withdrew six proposed ingredient readings after alternative consonant assignments performed equally well on unseen text. In August, Rozanova and Temerev found that locations at which transcribers marked uncertain spaces tend to be physically narrower. Predictability across apparent word boundaries differs from ordinary comparison prose. Both studies expose assumptions behind attempts to look up a Voynich “word.”',('withdraw','June withdrawal'),('roz','August preprint'))
span('September  /  Competing models fit different properties','Two papers appeared online in Cryptologia on September 7. Rod Kinnison showed that a verbose cipher applied to Latin can reproduce some unusually strong predictability inside tokens. On October 15 he corrected the denominator of an entropy calculation and reported that the comparative patterns persisted. Torsten Timm found near-neighbor relationships and directional changes consistent with copying and modifying earlier forms. Surviving page order may differ from production order, which complicates that inference.',('kinn','Kinnison'),('kinncorr','October correction'),('timm','Timm'))

page('What the latest sources add','October and November 2026')
span('October  /  The reordering headline has a narrower result','The Guardian reported the page-order work on October 6. On October 27 Carlos Rodríguez Morales tested the ordering method against other manuscripts and randomized controls. Gains of the size reported for competing Voynich orders could also arise without continuous text. This is a critique of the statistical inference using comparison material. The two streams on f78v and f81r remain visible and directly comparable.',('guardian','Guardian reporting'),('sing','Original July article'),('control','October methodological preprint'))
span('October 25–November 17  /  Tests on known texts','Zhang and Sheng compared 28 known texts in 16 languages. Copying models beat the tested single-key models on held-out properties, but some two-key and word-class encodings performed comparably. Their solvers recovered known plaintext in control texts and failed to produce legible manuscript text. Their November 4 revision leaves open other mechanisms and short embedded messages. In a November 17 preprint Carbó-Dorca found that positions four and five inside tokens resemble a fitted word-building model on one measure, while adjacent-word dependence could be as low as in some Latin technical prose. Neither result identifies a language.',('zhang','Zhang and Sheng, v2'),('qc','Carbó-Dorca, preprint'))
span('November 24–29  /  What to take from the blogs','Tamie Salter maps visible features before assigning functions, including stem-like channels on f22r and figures in different positions on f75r. A proposed link to women’s health is a historical hypothesis. Klaus Schmeh reviewed a viral women’s-health reading and observed that it supplied no procedure for translating the writing. Nick Pelling published a more directly testable observation about which glyphs can follow tall letters in the last quire. The replication on page 11 limits its scope.',('salter','Salter, November 24'),('schmeh','Schmeh, November 26'),('pelling','Pelling, November 29'))
span('The date boundary matters','The University of Malta listed a Voynich conference for December 9, after this review’s November 30 cutoff. A programme verifies scheduled talks. It cannot serve as evidence for their conclusions. Similarly, the multispectral images discussed in 2026 blogs were taken in 2014, and a set of ten pages was released in 2024. Pelling’s January 2026 proposal to read Occitan and “balsamina” on f17r concerns faint Roman-script marginalia and remains disputed.',('malta','Conference programme'),('msi','Imaging and release history'),('f17','January marginalia proposal'))

page('A legend for reading the folios','Visual anchors and their limits')
choices([
('Large plants','On f1v–f57r and later herbal leaves, isolated plants have roots, stalks and leaves with blocks of nearby writing. Treat a page provisionally as an entry about a depicted plant or a class of plants. Species, plant names, uses and dosage remain open. Some root shapes recur among the small fragments.'),
('Circular diagrams','f57v and ff67–70 show concentric writing, stars, faces and radial divisions. Some labels may identify elements or sectors. Specific identities such as the Pleiades require comparison outside the diagram. The diagrams do not establish a single type of celestial object across the section.'),
('Zodiac','f70v2–f73v gives a recognizable cycle from Pisces to Sagittarius. Aries and Taurus each appear twice, with two groups of fifteen. Two missing signs, Capricorn and Aquarius, are a reasonable reconstruction for the lost leaf f74. Distinguish visibly surviving symbols from that inference. A later hand supplied Romance month names.'),
('Pools and figures','ff75–84 contain figures, basins, pipes and streams, as well as continuous writing. Bathing, the body, fluids and medical or cosmological processes are candidate subjects. A physical continuation establishes how some pictures fit together. The figures cannot establish the authors’ gender or a particular treatment.'),
('Nine rosettes','On ff85–86 nine linked disks share paths, structures, stars and labels. The composition invites spatial or cosmological reading. Brewer and Lewis propose sex and conception, citing a medieval tradition of secrecy about women’s medicine. A Revelation comparison and map readings emphasize other features. The scaffold of nine connected forms is visible in all of these interpretations.'),
('Jars and fragments','f88r and later foldouts, especially ff99–102, show containers alongside rows of roots and leaves. “Pharmaceutical” describes the visual analogy to materia medica. The layout supports an inventory of substances or preparations as a working possibility. It does not assign an ingredient to a written label.'),
('Starred entries','On ff103–116r margin stars divide much of the running text into short units. “Recipes” is conventional. Lists, notes, prescriptions and other brief entries fit the layout. On f116r the stars stop while text continues. Even the boundaries deserve checking before one equates every star with one recipe.')])
refs(('curator','Beinecke guide'),('q09','Diagrams'),('q10','Zodiac'),('fwriting','Later writing'),('q14','Rosettes'),('brewer','Brewer and Lewis'),('rosettes','Gheuens and Rapaport'),('q20','Quire 20'))

page('Worked readings from the manuscript','How far the pictures and words take us')
span('The first words  /  f1r, PDF scan 3','In the Zandbergen–Landini EVA edition, the opening begins “fachys ykal ar ataiin”. EVA (the Extensible Voynich Alphabet, originally called the European Voynich Alphabet) uses familiar keyboard characters for unfamiliar pen shapes. A group such as ch need not represent two letters or those sounds. Spaces and alternative readings also depend on the edition. There is no reliable English gloss for the opening. Multispectral images reveal later alphabet columns on that same leaf, two Roman and one Voynich-like. Davis suggests Marci may have made them. The columns document an experiment by a reader, with no demonstrated working key.',('iv','EVA and transcriptions'),('msi','f1r imaging'))
span('A dated wheel  /  f70v2, scan 127','Two fish give a secure subject, Pisces. A later reader placed the recognizable month name “mars” in the wheel. The original script sits inside and around rings of star-bearing figures. There are 29 such figures and 30 labels in the folio inventory, including one central label. On f72r2, Gemini, 30 figures accompany 29 labels. A defensible English description is “the Pisces section of a zodiacal cycle, with labeled figures.” Treating one of the original labels as the word for March would require new evidence. Descriptions of the later Romance spelling differ on a more precise dialect attribution.',('q10','Pisces inventory'),('q11','Gemini inventory'),('fwriting','Month names'),('bow','Linguistic review'))
span('A repeated root  /  f18v and f102r2, scans 36 and 180','A bulb, a row of hooks and a curved tip recur on both drawings. This distinctive combination motivated a test. If the fragment bears the common plant name and the herbal entry gives the same written name, the label should recur in its text. Fragment 212 reads koldarod in EVA. The herbal page opens told, and koldarod occurs nowhere in that page’s paragraph text in either tested edition. The drawings remain strong evidence of a connection. Possible alternatives include a label for the part, property or preparation, or a differently written word.',('stolfi','Published illustrated matches'),('q19','Fragment context'),('iv','Transcriptions'))
span('A physical join  /  f78v and f81r, scans 142 and 147','On the separate scans, colored basins border passages of dense script. Place the photographs in physical sheet order and two watercourses cross the central fold. That establishes a relationship between the depicted pools and makes the adjacent passages natural candidates to compare. It supplies no pronunciation for “water,” and the textual sequence on the sheet remains a separate question.',('sing','Paired pages in the July study'),('control','Limits of sequence reconstruction'))

page('Can the plant pages give us a key?','Original text experiments')
head('A whole-leaf test of picture and vocabulary')
body('I restricted the comparison to pages classed as Currier A and Davis hand 1, and used paragraph text alone. For each eligible leaf the program builds a count vector of EVA tokens. It trains on other leaves and predicts “herbal” or “pharmaceutical” by vocabulary similarity. Holding out both sides and foldout panels together prevents one side of the same leaf from predicting the other. A stricter run holds out the whole quire.')
choices([
('One leaf withheld','42 of 47 herbal and 5 of 6 pharmaceutical leaves correctly classified. Balanced accuracy, the average of the two class-specific rates, was 86.3%.'),
('Whole quire withheld','43 of 47 herbal and 4 of 6 pharmaceutical leaves correctly classified. Balanced accuracy was 79.1%, against 50% for always guessing “herbal.” Both get 47/53 correct overall. The difference lies in recognizing the rarer class. The Takahashi transcription gives the same totals.'),
('What this permits','Vocabulary contains a section signal within the selected hand and variety. The six pharmaceutical leaves come from only two quires. Register, layout or production history could cause part of the effect. This is an exploratory test on one manuscript.')])
head('Do labels identify ingredients in the adjacent prose?')
body('On 15 eligible pharmaceutical panels from six leaves, 13 of 164 clear single-token fragment labels occur verbatim in the same panel’s prose. For example, f99r supplies okor, okeoly and dar. Reassigning the prose among panels within each leaf gives an average of 12 matches over all 4,608 permutations (one-sided exact p = 0.375). This shows why a single local match, such as dar, makes a poor translation key. With Takahashi’s transcription the result is 11/171 against 10.75 expected.')
head('Do the same drawings have the same written name?')
body('Of the nine published herbal–fragment matches, four fragments have no individual label. The remaining five yielded zero repeated labels on the matching herbal page in both editions. Four labels never occur in paragraph prose anywhere under the rules of this test. One, chokam, occurs on an unrelated herbal page, f52r, showing that the lookup can detect a match. The small, visually selected sample restricts the conclusion to a verbatim name-repeat rule for these cases.')
refs(('iv','Editions'),('spec','IVTFF format'),('stolfi','Drawing pairs'),('q15','f89 labels'),('q19','f102 labels'))

page('What a future reading must explain','Checks, scope and conclusions')
span('The zodiac has more labels than a simple day-number key allows','Across 12 zodiac panels there are 299 transcribed zodiac-element locations. In Zandbergen–Landini, 235 clearly readable single-token captions yield 203 distinct spellings, of which 180 occur only once. Takahashi gives 214 distinct forms in 241 such captions. Under either transcription, a key restricted to one fixed spelling for each of 30 day numbers fails. Names, degree descriptions, variable encodings and other systems remain possible.',('q10','Pisces'),('q11','Other zodiac panels'),('iv','Transcription catalogue'))
span('A rule on the last pages has exceptions elsewhere','In Quire 20, tall letters are conventionally represented in EVA by k, t, p and f. A horizontal stroke can intersect a tall form. Following Pelling’s November 29 post, I counted the sequence ch immediately after these forms in paragraph text, keeping drawing breaks as boundaries. In this quire ch follows an ordinary tall sign 859 times in Zandbergen–Landini and 876 in Takahashi. It follows the four intersected versions zero times in either. Across the manuscript’s paragraph text, two counterexamples appear in the former transcription and six in the latter. This is strong evidence for a local spelling constraint, with no need to guess what ch sounds like.',('pelling','November 29 specialist post'),('iv','Transcription editions'))
span('Coverage and reproducibility','I examined every image in the supplied 209-page PDF. Scans 3–206 cover the written and illustrated codex, and five images show covers or flyleaves. The 227 analytical panels span all 102 surviving numbered leaves. The Yale supplement restores the center of f72r3, folded under on scan 130. The main edition supplies 5,385 transcribed text locations. After conservative filtering, 37,608 of 39,026 candidate tokens enter the inventory. Counts from the two editions are kept separate throughout. Their agreement tests sensitivity to transcription, not independent authorship.')
span('Research cutoff and conclusion','Exa returned 425 search results across seven lines of inquiry, including duplicate URLs. Searches covered the primary object, codicology and provenance, historical decipherments, iconography, transcriptions, 2026 scholarship and current commentary. The selected source guide distinguishes institutional records, journal papers, preprints, journalism and blogs. Publication dates were checked at the publisher or repository wherever possible. The latest research supports a reading at the level of subject, structure and recurring images. A translation of the body text, its language, the identities of its makers and its intended use remain unresolved.')
refs(('archive','Supplied scan'),('yaleiiif','Yale manifest'),('folios','Panel guide'),('spec','Transcription specification'))
final()
