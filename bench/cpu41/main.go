package main

import (
	"bytes"
	"fmt"
	"os"
	"strconv"
	"syscall"
)

func prime(n uint64) bool {
	for d := uint64(2); d <= n/d; d++ {
		if n%d == 0 {
			return false
		}
	}
	return n >= 2
}

func main() {
	task, arg := os.Args[1], os.Args[2]
	if task == "primes" {
		end, err := strconv.ParseUint(arg, 10, 64)
		if err != nil {
			panic(err)
		}
		var count uint64
		for i := uint64(0); i < end; i++ {
			if prime(i) {
				count++
			}
		}
		fmt.Println(count)
		return
	}

	f, err := os.Open(arg)
	if err != nil {
		panic(err)
	}
	defer f.Close()
	info, err := f.Stat()
	if err != nil {
		panic(err)
	}
	data, err := syscall.Mmap(int(f.Fd()), 0, int(info.Size()), syscall.PROT_READ, syscall.MAP_PRIVATE)
	if err != nil {
		panic(err)
	}
	defer syscall.Munmap(data)
	if task == "delimiters" {
		fmt.Println(bytes.Count(data, []byte{44}), bytes.Count(data, []byte{10}))
		return
	}
	if task == "lines" {
		fmt.Println(bytes.Count(data, []byte{10}))
		return
	}
	var lines, words uint64
	gap := true
	for _, c := range data {
		if c == 10 {
			lines++
		}
		ws := (c >= 9 && c <= 13) || c == 32
		if !ws && gap {
			words++
		}
		gap = ws
	}
	fmt.Println(lines, words, len(data))
}
