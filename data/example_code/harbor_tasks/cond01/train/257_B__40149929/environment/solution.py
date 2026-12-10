/*
 *			BATPROBATPROBATPROBATPROBATPROBATPROBATPROBATPROBATPROBATPROBATPR
 * 			BATPROBATPROBATPROBATPROBATPROBATPROBATPROBATPROBATPROBATPROBATPR
 * 			BAT.             `PROBATPROBA|\___/|TPROBATPROB'             .ATP
 * 			BATPR.            `OBATPROBAT|     |PROBATPROBA'           .TPROB
 * 			BATPRO.            `BATPROBA/       \TPROBATP'            .ROBATP
 * 			BATPROB.                                                 .ATPROBA
 * 			BATPROB'                                                 `ATPROBA
 * 			BATPRO'                                                   `BATPRO
 * 			BATPROBATPROBATP`---._                     _.---'ROBATPROBATPROBA
 * 			BATPROBATPROBATPROBATPR--.             .--OBATPROBATPROBATPROBATP
 * 			BATPROBATPROBATPROBATPROBAT-.       .-PROBATPROBATPROBATPROBATPRO
 * 			BATPROBATPROBATPROBATPROBATPRO.   .BATPROBATPROBATPROBATPROBATPRO
 * 			BATPROBATPROBATPROBATPROBATPROB\ /ATPROBATPROBATPROBATPROBATPROBA
 * 			BATPROBATPROBATPROBATPROBATPROBAVTPROBATPROBATPROBATPROBATPROBATP
 *
 */

import java.io.*;
import java.util.*;

public class Main {
	public static char get(int i, char prev, int n, int m) {
		if (i % 2 == 0) {
			// petya
			if (prev == 'r') {
				if (n > 0) {
					return 'r';
				} else if (m > 0) {
					return 'b';
				} else {
					return 'n';
				}
			} else {
				if (m > 0) {
					return 'b';
				} else if (n > 0) {
					return 'r';
				} else {
					return 'n';
				}
			}
		} else {
			// vasya
			if (prev == 'r') {
				if (m > 0) {
					return 'b';
				} else if (n > 0) {
					return 'r';
				} else {
					return 'n';
				}
			} else {
				if (n > 0) {
					return 'r';
				} else if (m > 0) {
					return 'b';
				} else {
					return 'n';
				}
			}
		}
	}

	public static void main(String[] args) throws FileNotFoundException {
		// InputReader in = new InputReader(new FileInputStream("in.txt"));
		InputReader in = new InputReader(System.in);
		int n, m;
		n = in.nextInt();
		m = in.nextInt();
		char[] arr = new char[200010];
		int tempn = n - 1, tempm = m;
		arr[0] = 'r';
		int j = 1;
		while (true) {
			char temp = get(j, arr[j - 1], tempn, tempm);
			if (temp == 'n') {
				break;
			}
			if (temp == 'r') {
				arr[j] = 'r';
				tempn--;
			} else {
				arr[j] = 'b';
				tempm--;
			}
			j++;
		}
		int rp1 = 0, rv1 = 0;
		for (int i = 0; i < n + m - 1; i++) {
			if (arr[i] != arr[i + 1]) {
				rv1++;
			} else {
				rp1++;
			}
		}
		tempn = n;
		tempm = m - 1;
		arr[0] = 'b';
		j = 1;
		while (true) {
			char temp = get(j, arr[j - 1], tempn, tempm);
			if (temp == 'n') {
				break;
			}
			if (temp == 'r') {
				arr[j] = 'r';
				tempn--;
			} else {
				arr[j] = 'b';
				tempm--;
			}
			j++;
		}
		int rp2 = 0, rv2 = 0;
		for (int i = 0; i < n + m - 1; i++) {
			if (arr[i] != arr[i + 1]) {
				rv2++;
			} else {
				rp2++;
			}
		}

		if (rp1 > rp2) {
			System.out.println(rp1 + " " + rv1);
		} else if (rp1 <= rp2) {
			System.out.println(rp2 + " " + rv2);
		}
	}

}

class InputReader {

	public BufferedReader reader;
	public StringTokenizer tokenizer;

	public InputReader(InputStream stream) {
		reader = new BufferedReader(new InputStreamReader(stream), 256000 * 4);
		tokenizer = null;
	}

	public String next() {
		while (tokenizer == null || !tokenizer.hasMoreTokens()) {
			try {
				tokenizer = new StringTokenizer(reader.readLine());
			} catch (IOException e) {
				throw new RuntimeException(e);
			}
		}
		return tokenizer.nextToken();
	}

	public String nextLine() throws IOException {
		return reader.readLine();
	}

	public int nextInt() {
		return Integer.parseInt(next());
	}

	public long nextLong() {
		return Long.parseLong(next());
	}

	public double nextDouble() {
		return Double.parseDouble(next());
	}
}