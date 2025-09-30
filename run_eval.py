from __future__ import annotations
import argparse, json, time
import pandas as pd
from tqdm import tqdm
from agent.agent import SaaSAgent
from agent.utils import score_domain, to_registered_domain

def load_dataset(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    # accepted_domains is semicolon-separated
    df['accepted_list'] = df['accepted_domains'].apply(lambda s: [x.strip() for x in str(s).split(';') if x.strip()])
    return df

def evaluate(agent: SaaSAgent, df: pd.DataFrame, prompts, modes, model: str) -> pd.DataFrame:
    rows = []
    for _, row in tqdm(df.iterrows(), total=len(df)):
        app = row['app_name']
        accepted = row['accepted_list']
        ai_true = bool(row['ai_true'])
        for prompt in prompts:
            for mode in modes:
                out = agent.analyze(app, prompt=prompt, mode=mode)
                pred_url = out.get('official_website') or ''
                uses_ai = bool(out.get('uses_ai')) if out.get('uses_ai') is not None else None
                domain_correct = score_domain(pred_url, accepted)
                ai_correct = (uses_ai == ai_true) if uses_ai is not None else False
                combined = domain_correct and ai_correct
                rows.append({
                    'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                    'app_name': app,
                    'accepted_domains': ';'.join(accepted),
                    'ai_true': ai_true,
                    'prompt': prompt,
                    'mode': mode,
                    'model': model,
                    'pred_official_website': pred_url,
                    'pred_registered_domain': to_registered_domain(pred_url),
                    'pred_uses_ai': uses_ai,
                    'domain_correct': int(domain_correct),
                    'ai_correct': int(ai_correct),
                    'combined_success': int(combined),
                    'raw': out.get('raw'),
                    'evidence': out.get('evidence'),
                    'confidence': out.get('confidence'),
                })
    return pd.DataFrame(rows)

def aggregate_metrics(df: pd.DataFrame):
    grp = df.groupby(['prompt','mode']).agg(
        domain_acc=('domain_correct','mean'),
        ai_acc=('ai_correct','mean'),
        combined=('combined_success','mean'),
        n=('combined_success','count')
    ).reset_index()
    return grp

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dataset', default='data/apps_ground_truth.csv')
    ap.add_argument('--prompts', nargs='+', default=['v1','v2'])
    ap.add_argument('--modes', nargs='+', default=['no_tool','tool'])
    ap.add_argument('--model', default='gpt-4o-mini')
    ap.add_argument('--output', default='results/results.csv')
    args = ap.parse_args()

    df = load_dataset(args.dataset)
    agent = SaaSAgent(model=args.model)
    out_df = evaluate(agent, df, args.prompts, args.modes, args.model)

    # Save/append
    try:
        prev = pd.read_csv(args.output)
        out_df = pd.concat([prev, out_df], ignore_index=True)
    except FileNotFoundError:
        pass
    out_df.to_csv(args.output, index=False)

    # Print aggregate
    agg = aggregate_metrics(out_df)
    print("\nAggregate metrics (so far):\n")
    print(agg.to_string(index=False))

if __name__ == '__main__':
    main()
