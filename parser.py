"""
Parser para arquivos .dat no formato OPL (IBM CPLEX)
"""
import re
import logging
from typing import Dict, List, Any, Set, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)


class OPLParser:
    """Parser para arquivos .dat no formato OPL"""

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.content = ""
        self.data = {}

    def parse(self) -> Dict[str, Any]:
        """
        Parse completo do arquivo .dat

        Returns:
            Dict com todas as variáveis parseadas
        """
        logger.info(f"Parsing file: {self.file_path}")

        try:
            # Ler arquivo
            with open(self.file_path, 'r', encoding='utf-8') as f:
                self.content = f.read()

            # Remover comentários
            self.content = self._remove_comments(self.content)

            # Parse de cada tipo de variável
            self.data['Id'] = self._parse_simple_value('Id')
            self.data['c'] = self._parse_simple_value('c')
            self.data['n'] = self._parse_simple_value('n')
            self.data['Q'] = self._parse_simple_value('Q')

            # Parse de conjuntos
            self.data['N'] = self._parse_set('N')
            self.data['D'] = self._parse_set('D')

            # Parse de arrays
            self.data['m'] = self._parse_array('m')
            self.data['K'] = self._parse_nested_set('K')

            # cv pode ser valor único ou array
            self.data['cv'] = self._parse_cv('cv')

            # KT é opcional
            try:
                self.data['KT'] = self._parse_set('KT')
            except ValueError:
                self.data['KT'] = None

            # Parse de CJ (commodities por cliente) - array de conjuntos
            self.data['CJ'] = self._parse_commodity_array('CJ')

            # Parse de d (demandas - array multidimensional)
            self.data['d'] = self._parse_demand_array('d')

            # Parse da matriz de custos
            self.data['cost'] = self._parse_cost_matrix('cost')

            logger.info(f"Successfully parsed {self.file_path.name}")
            return self.data

        except Exception as e:
            logger.error(f"Error parsing {self.file_path}: {str(e)}")
            raise

    def _remove_comments(self, content: str) -> str:
        """Remove comentários // e /* */"""
        # Remove comentários de linha única
        content = re.sub(r'//.*?$', '', content, flags=re.MULTILINE)
        # Remove comentários de bloco
        content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
        return content

    def _parse_simple_value(self, var_name: str) -> int:
        """Parse valores simples: Id = 1;"""
        pattern = rf'{var_name}\s*=\s*(\d+)\s*;'
        match = re.search(pattern, self.content)
        if match:
            return int(match.group(1))
        raise ValueError(f"Variable {var_name} not found")

    def _parse_set(self, var_name: str) -> Set[int]:
        """Parse conjuntos: N = {1, 2, 3};"""
        pattern = rf'{var_name}\s*=\s*\{{([^}}]+)\}}\s*;'
        match = re.search(pattern, self.content)
        if match:
            elements = match.group(1).strip()
            if not elements:  # conjunto vazio
                return set()
            # Parse elementos separados por vírgula
            return set(int(x.strip()) for x in elements.split(','))
        raise ValueError(f"Set {var_name} not found")

    def _parse_array(self, var_name: str) -> List[int]:
        """Parse arrays simples: m = [5, 5];"""
        pattern = rf'{var_name}\s*=\s*\[([^\]]+)\]\s*;'
        match = re.search(pattern, self.content)
        if match:
            elements = match.group(1).strip()
            return [int(x.strip()) for x in elements.split(',')]
        raise ValueError(f"Array {var_name} not found")

    def _parse_nested_set(self, var_name: str) -> List[Set[int]]:
        """Parse conjuntos aninhados: K = [{1,2,3}, {4,5,6}];"""
        pattern = rf'{var_name}\s*=\s*\[([^\]]+)\]\s*;'
        match = re.search(pattern, self.content)
        if match:
            content = match.group(1).strip()
            # Encontrar todos os conjuntos {x,y,z}
            set_pattern = r'\{([^}]*)\}'
            sets = re.findall(set_pattern, content)
            result = []
            for s in sets:
                if s.strip():
                    result.append(set(int(x.strip()) for x in s.split(',')))
                else:
                    result.append(set())
            return result
        raise ValueError(f"Nested set {var_name} not found")

    def _parse_cv(self, var_name: str) -> Any:
        """
        Parse cv que pode ser valor único ou array: cv=50 ou cv=[1,1]

        Returns:
            Int ou List[int]
        """
        # Tentar como array primeiro
        try:
            pattern = rf'{var_name}\s*=\s*\[([^\]]+)\]\s*;'
            match = re.search(pattern, self.content)
            if match:
                elements = match.group(1).strip()
                return [int(x.strip()) for x in elements.split(',')]
        except:
            pass

        # Tentar como valor único
        pattern = rf'{var_name}\s*=\s*(\d+)\s*;'
        match = re.search(pattern, self.content)
        if match:
            return int(match.group(1))

        raise ValueError(f"Variable {var_name} not found")

    def _parse_commodity_array(self, var_name: str) -> List[Set[int]]:
        """
        Parse commodities por cliente como array de conjuntos:
        CJ=[{2},{1,2},{1,2},{2}];

        Returns:
            Lista de sets de commodities (índice 0 = cliente 1)
        """
        # Mesmo padrão de nested set
        pattern = rf'{var_name}\s*=\s*\[([^\]]+)\]\s*;'
        match = re.search(pattern, self.content)
        if match:
            content = match.group(1).strip()
            # Encontrar todos os conjuntos {x,y,z}
            set_pattern = r'\{([^}]*)\}'
            sets = re.findall(set_pattern, content)
            result = []
            for s in sets:
                if s.strip():
                    result.append(set(int(x.strip()) for x in s.split(',')))
                else:
                    result.append(set())
            return result
        raise ValueError(f"Commodity array {var_name} not found")

    def _parse_demand_array(self, var_name: str) -> List[List[int]]:
        """
        Parse array de demandas multidimensional: d = [[10,20], [15,25]];

        Returns:
            Lista de listas com demandas por commodity
        """
        pattern = rf'{var_name}\s*=\s*\[([^\]]*(?:\[[^\]]*\][^\]]*)*)\]\s*;'
        match = re.search(pattern, self.content)
        if match:
            content = match.group(1).strip()
            result = []

            # Encontrar todos os arrays internos [x,y]
            inner_array_pattern = r'\[([^\]]+)\]'
            for inner_match in re.finditer(inner_array_pattern, content):
                values_str = inner_match.group(1).strip()
                values = [int(x.strip()) for x in values_str.split(',')]
                result.append(values)

            return result
        raise ValueError(f"Demand array {var_name} not found")

    def _parse_cost_matrix(self, var_name: str) -> List[Tuple[int, int, float]]:
        """
        Parse matriz de custos: cost = #[<1,2>:10.5, <1,3>:20.0]#;

        Returns:
            Lista de tuplas (from, to, cost)
        """
        # Pattern que aceita tanto ]#; quanto ];
        pattern = rf'{var_name}\s*=\s*#\[(.*?)\]#?\s*;'
        match = re.search(pattern, self.content, re.DOTALL)
        if match:
            content = match.group(1).strip()
            result = []

            # Parse cada entrada <i,j>:cost
            entry_pattern = r'<(\d+)\s*,\s*(\d+)>\s*:\s*([\d.]+)'
            for match in re.finditer(entry_pattern, content):
                from_node = int(match.group(1))
                to_node = int(match.group(2))
                cost = float(match.group(3))
                result.append((from_node, to_node, cost))

            return result
        raise ValueError(f"Cost matrix {var_name} not found")


def parse_dat_file(file_path: Path) -> Dict[str, Any]:
    """
    Função auxiliar para parse de arquivo .dat

    Args:
        file_path: Caminho para arquivo .dat

    Returns:
        Dict com dados parseados
    """
    parser = OPLParser(file_path)
    return parser.parse()
