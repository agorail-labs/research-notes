// AGRN-0001 minimal example — sepa 0.10.0 (pre-fix).
//
// Two pain.002 reports differ ONLY in OrgnlUETR. In 0.10.0,
// TransactionStatus preserves OrgnlInstrId and OrgnlEndToEndId but has
// no UETR field at all, so the two reports parse identically.
//
// Executed 2026-12-20; output matches ../EXAMPLE_SPEC.md §3.

use sepa::parse_pain002;
use std::env;
use std::fs;

fn main() {
    let args: Vec<String> = env::args().collect();
    let alpha_path = args
        .get(1)
        .map(String::as_str)
        .unwrap_or("../fixtures/report_alpha.xml");
    let beta_path = args
        .get(2)
        .map(String::as_str)
        .unwrap_or("../fixtures/report_beta.xml");

    let alpha_xml = fs::read_to_string(alpha_path).expect("read alpha fixture");
    let beta_xml = fs::read_to_string(beta_path).expect("read beta fixture");

    let alpha = parse_pain002(&alpha_xml).expect("parse alpha");
    let beta = parse_pain002(&beta_xml).expect("parse beta");

    // There is no tx.uetr / tx.refs to read in 0.10.0 — that is the finding.
    println!(
        "alpha: uetr=<not exposed by sepa 0.10.0> rejected_rows={}",
        alpha.rejected_transactions().len()
    );
    println!(
        "beta:  uetr=<not exposed by sepa 0.10.0> rejected_rows={}",
        beta.rejected_transactions().len()
    );

    let alpha_ser = serde_json::to_string(&alpha).expect("serialize alpha");
    let beta_ser = serde_json::to_string(&beta).expect("serialize beta");
    println!("parsed documents identical: {}", alpha_ser == beta_ser);
}
