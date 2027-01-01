//! Linux x86-64 reference for compare_rust.py. The harness owns the fixture.
use std::{env, ffi::c_void, fs::File, os::fd::AsRawFd, ptr, slice};

unsafe extern "C" {
    fn mmap(addr: *mut c_void, len: usize, prot: i32, flags: i32, fd: i32, offset: i64) -> *mut c_void;
    fn munmap(addr: *mut c_void, len: usize) -> i32;
}

fn prime(n: u64) -> bool {
    let mut d = 2;
    while d <= n / d {
        if n % d == 0 { return false; }
        d += 1;
    }
    n >= 2
}

fn main() {
    let mut args = env::args().skip(1);
    let task = args.next().unwrap();
    let arg = args.next().unwrap();
    if task == "primes" {
        let end: u64 = arg.parse().unwrap();
        println!("{}", (0..end).filter(|&i| prime(i)).count());
        return;
    }

    let f = File::open(arg).unwrap();
    let n = f.metadata().unwrap().len() as usize;
    assert!(n > 0 && n <= isize::MAX as usize);
    // SAFETY: the driver keeps this regular file unchanged for the entire run.
    // PROT_READ | MAP_PRIVATE in separate arguments. Check for MAP_FAILED.
    let ptr = unsafe { mmap(ptr::null_mut(), n, 1, 2, f.as_raw_fd(), 0) };
    assert!(!ptr.is_null() && ptr as isize != -1);
    // SAFETY: valid mapping, n bytes, immutable until the last access below.
    let data = unsafe { slice::from_raw_parts(ptr.cast::<u8>(), n) };
    match task.as_str() {
        "lines" => println!("{}", data.iter().filter(|&&c| c == 10).count()),
        "delimiters" => {
            let (mut commas, mut lf) = (0u64, 0u64);
            for &c in data {
                commas += u64::from(c == b',');
                lf += u64::from(c == b'\n');
            }
            println!("{commas} {lf}");
        }
        "words" => {
            let (mut lines, mut words, mut gap) = (0u64, 0u64, true);
            for &c in data {
                if c == 10 { lines += 1; }
                let ws = (9..=13).contains(&c) || c == 32;
                if !ws && gap { words += 1; }
                gap = ws;
            }
            println!("{lines}\n{words}\n{n}");
        }
        _ => panic!("unknown task"),
    }
    // SAFETY: same address and length as the mapping, no further references.
    assert_eq!(unsafe { munmap(ptr, n) }, 0);
}
