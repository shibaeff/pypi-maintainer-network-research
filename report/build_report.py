"""Build the standalone report using the supplied official course class."""
from pathlib import Path
import csv,json,shutil,hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

BASE=Path(__file__).resolve().parent / 'data'
OUT=Path(__file__).resolve().parent

results=json.loads((BASE/'mixed_results.json').read_text())
failures=list(csv.DictReader((BASE/'mixed_failure_exposure.csv').open()))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.bbox':'tight'})
colors=['#005B96','#008A87','#D27A25'];categories=['single_account','small_team','organised_or_larger'];names=['Single-account','Small team','Organisation / larger']
fig,ax=plt.subplots(figsize=(7.8,2.65));x=np.arange(3);width=.34
for shift,scope,label,color in [(-width/2,'all','All 1,059 packages','#005B96'),(width/2,'core','Fixed 1,000-package core','#008A87')]:
 vals=[results['coverage'][scope]['mixed_registry'][c] for c in categories]
 bars=ax.bar(x+shift,vals,width,label=label,color=color)
 ax.bar_label(bars,padding=3)
ax.set_xticks(x,names);ax.set_ylabel('Packages');ax.set_ylim(0,530);ax.legend(frameon=False,loc='upper right');fig.tight_layout();fig.savefig(OUT/'coverage.pdf');plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(7.8,2.75))
for ax,variant,title in zip(axs,['all','unconditional'],['All recorded edges','Conditional edges excluded']):
 row=results['mixing']['mixed_registry/known/'+variant]
 ax.hist(np.array(row['null'])*100,bins=22,color='#005B96',alpha=.8,label='500 label shuffles')
 ax.axvline(row['same_category_fraction']*100,color='#D27A25',linewidth=2,label='Observed')
 ax.set_title(title);ax.set_xlabel('Same-category edges (%)');ax.set_ylabel('Randomisations');ax.legend(frameon=False,fontsize=8)
fig.tight_layout();fig.savefig(OUT/'mixing.pdf');plt.close(fig)
fig,axs=plt.subplots(2,2,figsize=(7.8,5.0),sharey=True)
for row,kind in enumerate(['accounts','orgs']):
 for col,variant in enumerate(['closure_all','closure_unconditional']):
  ax=axs[row,col];rows={a['category']:a for a in failures if a['policy']=='mixed_registry' and a['kind']==kind and a['variant']==variant and a['budget']=='1'}
  target=[float(rows[c]['within_group_fraction'])*100 for c in categories];random=[float(rows[c]['random_within_group_mean'])*100 for c in categories]
  ax.bar(x-.18,target,.36,color='#005B96',label='Highest-exposure unit')
  ax.bar(x+.18,random,.36,color='#008A87',label='Random-unit mean')
  ax.set_xticks(x,['Single','Small','Org./larger']);ax.set_ylim(0,65);ax.set_title(('Account' if kind=='accounts' else 'Organisation')+' failure: '+('all edges' if col==0 else 'unconditional'))
  ax.set_ylabel('Within-group exposure (%)');ax.legend(frameon=False,fontsize=7)
fig.tight_layout();fig.savefig(OUT/'group_exposure.pdf');plt.close(fig)

def pvalue_table():
 rows=[]
 for policy,label in [('size_only','Size only'),('mixed_provisional','Company-proxy mix'),('mixed_registry','Combined classification')]:
  nums=[results['centrality'][f'{policy}/known/{m}'] for m in ['reverse_reach','pagerank','betweenness']]
  rows.append(label+' & '+str(nums[0]['n'])+' & '+' & '.join(f"{v['p_plus_one']:.4f}" for v in nums)+r' \\')
 return '\n'.join(rows)

tex=r'''\documentclass{Resources/netsci-project}
\usepackage[T1]{fontenc}
\usepackage[authoryear]{natbib}
\usepackage{booktabs,placeins}
\let\href\relax
\usepackage[hidelinks]{hyperref}
\emergencystretch=3em
\subjectarea{Network Science}
\begin{document}
\firstpage{1}
\title{Who Controls Open-Source Ecosystems?\\Dependency Structure, Maintainer Groups and Structural Failure Exposure}
\author{Nicolai August Lyholm, Pavel Shibaev}
\course{NetworksScience 22MI0019 26HS}
\school{Faculty of Business, Economics and Informatics}
\date{9 December 2026}
\maketitle
\begin{abstract}
This study combines recorded maintainer-account counts with organisational ownership records to classify 1,059 PyPI packages into three operational groups. Classification uses account counts, registered organisation ownership and provisional company metadata; unavailable individual-account counts are not imputed. The resulting groups contain 450 single-account packages, 436 small-team packages and 173 organisation-backed or larger-team packages. Adjusted centrality tests are non-significant, whereas same-category dependency mixing exceeds the label-shuffle baseline with and without conditional edges. Failure exposure is substantial and differs across groups. Organisation ownership, company status and team size are distinct underlying measurements; the combined groups are operational categories rather than a verified census of corporate control.
\end{abstract}
\section{Introduction}
The study addresses three research questions: \textbf{RQ1}, do package groups occupy different network positions after adjustment for observed characteristics? \textbf{RQ2}, how do affiliation concentration and recorded maintainer counts relate to dependency exposure? \textbf{RQ3}, how does hypothetical failure exposure compare across affiliation units and package groups under randomised controls?

The classification distinguishes single-account, small-team and organisation-backed/larger packages. It provides an operational description of recorded governance and team size, rather than a direct company-versus-volunteer contrast.
\section{Data Collection \& Data Description}
The dependency graph contains 1,000 popularity-ranked core packages and 59 additional closure packages, connected by 2,371 dependent-to-dependency edges, including 225 flagged conditional edges. The closure extends paths; the exposure denominator stays at 1,000 core packages. It is not a random sample of PyPI.

\textbf{Organisation ownership.} For 67 packages without listed individual accounts or a mapped-company classification in the source data, organisational ownership is documented by a database-backed PyPI Owner section linking to a registered organisation. Examples include Pallets, the Python Software Foundation, Trio and NVIDIA. Ownership observations were retrieved on 9 December 2026; the dependency graph is dated 19 November 2026. Ownership at the exact graph-snapshot date is not independently established. Each observation retains its project URL, organisation link, retrieval time and source hash. A vendor-source audit supports NVIDIA corporate backing for 26 packages; other organisation owners are not automatically corporations.
\clearpage
\section{Methodology}
\subsection{An exhaustive combined rule}
Apply the organisation branch first. The final label is \textbf{organisation-backed/larger} when a registered PyPI organisation owner is observed, a mapped-company proxy is present, or more than ten unique accounts are recorded. Otherwise, exactly one recorded account gives \textbf{single-account}; two to ten gives \textbf{small team}.

The combined rule assigns every package a substantive group. Individual-account rosters are unavailable for 68 packages, including 66 in the core, and are excluded from count-based analyses. The 96 mapped-company labels are provisional; the organisation-owner collection does not independently validate them. Registered community organisations and foundations belong to the organised group without being called companies.

\begin{figure}[htbp]\centering
\includegraphics[width=\linewidth]{coverage.pdf}
\caption{Coverage under the combined classification rule. The organisation-backed/larger group includes observed organisation ownership, provisional company metadata and larger recorded teams. It should not be read as a count of verified corporations.}
\end{figure}
\subsection{Randomised comparisons}
\textbf{Centrality:} rank-transform reverse reach, PageRank and betweenness, then residualise on an intercept, log-one-plus downloads, in-degree, out-degree and strongly-connected-component dependency depth. Compare the between-category fraction of residual variation with 200 shuffled-label statistics. Categories retain their sizes within each eligible subset; exploratory plus-one upper-tail p-values are reported.

\textbf{Mixing:} hold the directed core graph fixed and shuffle group labels 500 times. The statistic is the fraction of edges joining packages in the same category. Repeat with conditional edges excluded. Category counts are preserved; category-specific degree distributions are not.

\textbf{Failures:} construct account and organisation portfolios from the recorded package--affiliation links. An affiliation-unit failure disables all its recorded packages and exposes their upstream dependents. Deduplicate packages and intersect with the fixed core. Compare static high-exposure targeting with 200 uniform random-unit failures, then disaggregate exposed outcomes by package category. Organisation-owner observations inform category assignment but are not incorporated as additional publishing accounts or failure portfolios. Group-specific exposure uses each group's size as denominator; whole-core exposure uses 1,000.
\clearpage
\section{Results}
\subsection{RQ1: adjusted centrality differences}
\begin{center}\small
\begin{tabular}{lrrrr}\toprule
Classification & Core $n$ & Reach $p$ & PageRank $p$ & Betweenness $p$\\\midrule
@@PVALUES@@
\bottomrule\end{tabular}
\end{center}
No displayed diagnostic reaches nominal 5\%. Under the combined classification, the residual between-group fractions are only 0.000366 for reach, 0.000230 for PageRank and 0.000247 for betweenness. These are descriptive diagnostic statistics; neither non-rejection nor small fitted group differences establishes equivalence. Degree adjustment changes the question by removing associations already represented by local connectivity.
\subsection{Mixing persists across dependency definitions}
The observed same-category edge fractions are 47.59\% with all edges and 47.41\% without conditional edges. Their shuffle means are 37.53\% and 37.57\%, respectively. Both tests return the minimum attainable plus-one p-value, $1/501 \simeq 0.0020$. This supports non-random mixing relative to the specified label-shuffle baseline, not a corporate effect or degree-conditioned assortativity.
\begin{figure}[htbp]\centering
\includegraphics[width=\linewidth]{mixing.pdf}
\caption{Observed within-category dependency mixing versus 500 fixed-graph label permutations. The category counts stay fixed; package labels move. The result answers a different question from adjusted centrality comparisons.}
\end{figure}
\subsection{RQ2: recorded account count is weakly associated with reach}
Among the 934 core packages with at least one recorded account, account count and reverse reach have Spearman $\rho=0.04565$ (exploratory asymptotic $p=0.1633$). Across all 991 packages with recorded accounts, $\rho=0.03363$ ($p=0.2902$). Neither comparison supports a strong association. Both comparisons exclude packages with unavailable individual-account rosters rather than treating missing counts as observed zeros.

Incidence concentration is account HHI 0.002276 and organisation/domain HHI 0.006191. They describe package--affiliation links, not exclusive package ownership or independent people. Complete category assignment does not establish unavailable individual-account counts.
\clearpage
\subsection{RQ3: exposure differs across outcome groups}
\begin{figure}[htbp]\centering
\includegraphics[width=\linewidth]{group_exposure.pdf}
\caption{Failure of the highest-exposure account or organisation, compared with the mean of 200 random units, split by the three core groups. Bars use \emph{within-group} denominators: 418 single-account, 420 small-team and 162 organised/larger packages. Each graph definition re-ranks units, so the highest-exposure unit can change. These are structural stress scenarios, not outage probabilities or significance tests.}
\end{figure}
For the all-edge highest-exposure account failure, 131 of 418 single-account packages, 140 of 420 small-team packages and 77 of 162 organised/larger packages are exposed. Their union is 348 of the 1,000 core packages. Group-specific fractions are therefore not directly additive; counts can be summed because categories are disjoint.

The aggregate maxima are 34.8\% for accounts and 40.0\% for organisations/domains with all edges, versus 22.5\% and 27.4\% after excluding conditional edges. The organisation portfolio-alignment p-value is 0.0199 with all edges and 0.1542 without conditional edges, indicating sensitivity to the dependency definition.
\clearpage
\section{Discussion \& Conclusion}
Individual-account rosters and organisational ownership describe distinct aspects of package governance. An organisation-owned package can lack a public individual-account roster, while still receiving an operational category. The organisation-backed/larger group includes community organisations, foundations, provisional company-labelled packages and larger recorded teams, without treating these forms as equivalent.

The results distinguish network position, mixing and exposure. Adjusted centrality diagnostics provide no clear evidence of group differences. Dependency edges nevertheless connect same-group packages more often than the fixed-graph label-shuffle baseline predicts, with a similar pattern after conditional-edge exclusion. Maintainer-account counts are weakly related to reverse reach among packages with observed rosters. These findings concern different network properties and should not be collapsed into a single claim about corporate control.

Group-stratified failures describe how structural exposure is distributed across the core under the recorded account and organisation failure model. Further work should establish a consistently observed affiliation layer for all packages, validate environment-specific dependency paths and model redundancy among multiple maintainers.
\subsection{Limits of inference}
The sample is popularity-selected and its dependency closure is incomplete. Corporate proxies are unverified, while direct organisation-owner observations cover 67 packages selected for absent individual-account data and were collected after the graph snapshot. An organisation owner provides neither a human headcount nor proof of unilateral publishing authority. Same-category mixing is not conditioned on degree, all tests are exploratory and uncorrected, and repeated policies include overlapping tests rather than independent replications. Failure scenarios use an incomplete recorded affiliation layer and assume every affiliated package fails together; they omit maintainer redundancy, version solving, actual installation environments and recovery. Conditional-edge exclusion is a sensitivity scenario, not a fully specified environment.
\subsection{Reproduction and source evidence}
Run \texttt{python run\_all.py} from the accompanying research-code bundle after installing \texttt{requirements.txt}. The executed analysis includes 24 adjusted centrality diagnostics, 16 mixing diagnostics, 480 stratified failure records and 32 passing unique tests. These totals include policy and missingness sensitivities. Full randomisation draws, matrices, denominators, source records and retrieval timestamps are retained in the research outputs.

Example primary sources, with full visible URLs:\\
\url{https://pypi.org/project/click/}\\
\url{https://pypi.org/org/pallets/}\\
\url{https://pypi.org/project/nvidia-cublas-cu12/}\\
\url{https://pypi.org/org/nvidia/}\\
\url{https://pypi.org/project/cachecontrol/}\\
\url{https://pypi.org/org/psf/}

\section*{Author Contributions}
Individual author contributions require confirmation before formal submission.
\end{document}
'''
tex=tex.replace('@@PVALUES@@',pvalue_table())
(OUT/'main.tex').write_text(tex)
# Compact provenance accompanying the editable source.
manifest={name:hashlib.sha256((BASE/name).read_bytes()).hexdigest() for name in ['mixed_results.json','mixed_failure_exposure.csv','mixed_labels.csv','results.json']}
(OUT/'input_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(OUT)
