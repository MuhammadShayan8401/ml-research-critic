import SectionCard from './SectionCard'
import VerdictStamp from './VerdictStamp'
import SourcesList from './SourcesList'
import './CritiqueResult.css'

export default function CritiqueResult({ result }) {
  if (!result) return null

  return (
    <div className="critique-result">
      <div className="critique-result__masthead">
        <div>
          <span className="critique-result__eyebrow">Review Findings</span>
          <h2 className="critique-result__question">{result.research_question}</h2>
        </div>
        <VerdictStamp verdict={result.verdict} confidence={result.confidence} />
      </div>

      <SourcesList sources={result.retrieved_sources} />

      <div className="critique-result__grid">
        <SectionCard number="01" title="Hypothesis" content={result.hypothesis} />
        <SectionCard number="02" title="Key Assumptions" content={result.assumptions} />
        <SectionCard number="03" title="Potential Risks" content={result.risks} tone="risk" />
        <SectionCard
          number="04"
          title="Dataset Concerns"
          content={result.dataset_concerns}
          tone="risk"
        />
        <SectionCard
          number="05"
          title="Methodology Concerns"
          content={result.methodology_concerns}
          tone="caution"
        />
        <SectionCard number="06" title="Recommended Baseline" content={result.baseline} tone="action" />
        <SectionCard number="07" title="Recommended Metrics" content={result.metrics} tone="action" />
        <SectionCard
          number="08"
          title="Recommended Experiments"
          content={result.experiments}
          tone="action"
        />
        <SectionCard number="09" title="Ablation Study" content={result.ablations} tone="action" />
        <SectionCard
          number="10"
          title="Falsification Criteria"
          content={result.falsification_criteria}
          tone="caution"
        />
        <SectionCard
          number="11"
          title="Missing Information"
          content={result.missing_information}
          tone="caution"
        />
      </div>
    </div>
  )
}
