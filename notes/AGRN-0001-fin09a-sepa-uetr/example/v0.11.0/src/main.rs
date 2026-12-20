// AGRN-0001 minimal example — sepa 0.11.0 (maintainer's fix, hupe1980/sepa#1).
//
// Same two fixtures as the 0.10.0 example. In 0.11.0 the UETR is preserved
// inside the shared TransactionRefs as tx.refs.uetr, so the two reports
// parse to different results and each identifies its own invoice.
//
// Executed 2026-12-20; output matches ../EXAMPLE_SPEC.md §4.

use sepa::parse_pain002;
use std::env;
use std::fs;

/// Returns (serialized parsed document, the row's UETR, rejected row count).
fn parse_and_uetr(xml: &str) -> (String, Option<String>, usize) {
    let doc = parse_pain002(xml).expect("parse");
    let tx = &doc.payment_info_statuses[0].transactions[0];
    let uetr = tx.refs.uetr.clone();
    let rejected = doc.rejected_transactions().len();
    let ser = serde_json::to_string(&doc).expect("serialize");
    (ser, uetr, rejected)
}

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

    let (alpha_ser, alpha_uetr, alpha_rej) = parse_and_uetr(&alpha_xml);
    let (beta_ser, beta_uetr, beta_rej) = parse_and_uetr(&beta_xml);

    println!("alpha: uetr={alpha_uetr:?} rejected_rows={alpha_rej}");
    println!("beta:  uetr={beta_uetr:?} rejected_rows={beta_rej}");
    println!("parsed documents identical: {}", alpha_ser == beta_ser);
}
