#include<bits/stdc++.h>
using namespace std;


typedef long long ll ; 



int main(){
	int t ; 
	cin>>t ; 
	while(t--){
	
	int n , p ;
	cin>>n>>p ; 
	int k = 2*n + p ; 
	int d = 0 ; 
	for(int i = 1 ; i<=n ; i++){
		for(int j = i+1 ; j<=n ; j++){
			cout<<i<<' '<<j<<endl ; 
			d++ ; 
			if (d==k) break ; 
		}
		if (d==k) break ; 
		
	}}
	
	
}