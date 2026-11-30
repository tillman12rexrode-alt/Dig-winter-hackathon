"""Small, safe arithmetic formula evaluator for the existing research snapshot."""
import ast
import operator
import numpy as np
import pandas as pd

ALIASES = {'price':'Price ($)','pe':'P/E','pb':'P/B','ps':'P/S','pocf':'P/OCF','cap_b':'Market cap proxy ($B)','earnings_yield':'Earnings yield (%)','revenue_growth':'Revenue growth (%)','eps_growth':'EPS growth (%)','net_margin':'Net margin (%)','roe':'ROE (%)','roa':'ROA (%)','beta':'Beta','volatility':'Annual volatility (%)','sharpe':'Sharpe','sortino':'Sortino','rsi':'RSI 14','return_1m':'1M return (%)','return_3m':'3M return (%)','return_1y':'1Y return (%)','sma200_gap':'Above SMA 200 (%)','liabilities_assets':'Liabilities / assets (%)'}

def calculate_formula(frame: pd.DataFrame, expression: str) -> pd.Series:
    """Evaluate only finite constants, approved metric names and arithmetic."""
    if not expression.strip() or len(expression)>250: raise ValueError('Enter an arithmetic formula up to 250 characters.')
    try: tree=ast.parse(expression,mode='eval')
    except SyntaxError as e: raise ValueError('Check the formula syntax.') from e
    if sum(1 for _ in ast.walk(tree))>80: raise ValueError('Keep the formula to fewer than 80 elements.')
    def evaluate(node: ast.AST, depth: int=0):
        if depth>12: raise ValueError('The formula is nested too deeply.')
        if isinstance(node,ast.Expression): return evaluate(node.body,depth+1)
        if isinstance(node,ast.Constant) and type(node.value) in (int,float):
            if abs(node.value)>10000 or not np.isfinite(node.value): raise ValueError('Constants must be finite and between −10000 and 10000.')
            return float(node.value)
        if isinstance(node,ast.Name) and node.id in ALIASES:
            return frame[ALIASES[node.id]].astype(float)
        if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
            result=evaluate(node.operand,depth+1)
            return -result if isinstance(node.op,ast.USub) else result
        if isinstance(node,ast.BinOp) and isinstance(node.op,(ast.Add,ast.Sub,ast.Mult,ast.Div)):
            left=evaluate(node.left,depth+1);right=evaluate(node.right,depth+1)
            if isinstance(node.op,ast.Div):
                if isinstance(right,pd.Series): right=right.replace(0,np.nan)
                elif right==0: return np.nan
            operations={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv}
            with np.errstate(all='ignore'): return operations[type(node.op)](left,right)
        raise ValueError('Use the listed metric names, numbers, parentheses and + − * / only.')
    result=evaluate(tree)
    if not isinstance(result,pd.Series): result=pd.Series(result,index=frame.index)
    return result.replace([np.inf,-np.inf],np.nan).rename('Custom formula')
