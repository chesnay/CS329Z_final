#include <iostream>
#include <set>

int main()
{
	std::set<int> set1, set2;
	for(int i = 0; i < 8; i++)
	{
		int x, y;
		std::cin >> x >> y;
		set1.insert(x);
		set2.insert(y);
	}
	if(set1.size() == 3 && set2.size() == 3) std::cout << "respectable" << std::endl; else std::cout << "ugly" << std::endl;
	return 0;
}