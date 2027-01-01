// Executable specification for the arithmetic agreement test.
use std::io::{self, BufRead};
fn main() {
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let mut fields = line.split_whitespace();
        let a: u64 = fields.next().unwrap().parse().unwrap();
        let b: u64 = fields.next().unwrap().parse().unwrap();
        for value in [a.checked_add(b), a.checked_sub(b), a.checked_mul(b)] {
            match value {
                Some(x) => println!("{}", x),
                None => println!("overflow"),
            }
        }
    }
}
