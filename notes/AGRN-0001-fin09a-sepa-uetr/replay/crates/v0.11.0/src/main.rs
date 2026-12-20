use sepa::parse_pain002;
use std::collections::BTreeMap;
use std::{env, fs};

fn find_key(v: &serde_json::Value, names: &[&str]) -> String {
    // search object recursively for any of the key names with a string/null value
    match v {
        serde_json::Value::Object(m) => {
            for (k, val) in m {
                if names.contains(&k.as_str()) {
                    if let Some(s) = val.as_str() { return s.to_string(); }
                    if val.is_null() { return String::new(); }
                }
            }
            for (_k, val) in m {
                let r = find_key(val, names);
                if !r.is_empty() { return r; }
            }
            String::new()
        }
        serde_json::Value::Array(a) => {
            for val in a { let r = find_key(val, names); if !r.is_empty() { return r; } }
            String::new()
        }
        _ => String::new(),
    }
}

fn csvq(s: &str) -> String { format!("\"{}\"", s.replace('"', "\"\"")) }

fn main() {
    let args: Vec<String> = env::args().collect();
    let dir = &args[1];
    let out_path = &args[2];
    let hash_path = &args[3];
    let mut files: Vec<_> = fs::read_dir(dir).unwrap().filter_map(|e| e.ok()).filter(|e| e.path().extension().map(|x| x == "xml").unwrap_or(false)).collect();
    files.sort_by_key(|e| e.file_name());
    let mut out = String::from("fixture,tx_index,parsed_uetr,parsed_e2e,parsed_instr,parsed_status,parse_error\n");
    let mut hashes = String::from("fixture,tx_count,doc_serde_sha256\n");
    for f in files {
        let name = f.file_name().to_string_lossy().to_string();
        let xml = fs::read_to_string(f.path()).unwrap();
        match parse_pain002(&xml) {
            Ok(doc) => {
                let ser = serde_json::to_string(&doc).unwrap_or_default();
                let digest = {
                    // simple FNV-1a hash for collision comparison (deterministic, stdlib only)
                    let mut h: u64 = 0xcbf29ce484222325;
                    for b in ser.as_bytes() { h ^= *b as u64; h = h.wrapping_mul(0x100000001b3); }
                    format!("{:016x}", h)
                };
                let mut idx = 0usize;
                let mut txcount = 0usize;
                for block in &doc.payment_info_statuses {
                    for tx in &block.transactions {
                        let v = serde_json::to_value(tx).unwrap_or(serde_json::Value::Null);
                        let uetr = find_key(&v, &["uetr", "original_uetr", "OrgnlUETR"]);
                        let e2e = find_key(&v, &["end_to_end_id", "original_end_to_end_id"]);
                        let instr = find_key(&v, &["instruction_id", "original_instruction_id"]);
                        let status = find_key(&v, &["status", "TxSts", "tx_status"]);
                        out += &format!("{},{},{},{},{},{},\n", csvq(&name), idx, csvq(&uetr), csvq(&e2e), csvq(&instr), csvq(&status));
                        idx += 1; txcount += 1;
                    }
                }
                hashes += &format!("{},{},{}\n", csvq(&name), txcount, digest);
            }
            Err(e) => {
                out += &format!("{},0,\"\",\"\",\"\",\"\",\"{:?}\"\n", csvq(&name), e);
                hashes += &format!("{},ERROR,\n", csvq(&name));
            }
        }
    }
    let _ = BTreeMap::<String, String>::new();
    fs::write(out_path, out).unwrap();
    fs::write(hash_path, hashes).unwrap();
    println!("done");
}
