// Defines the grammar for the Mini-C language
grammar MiniC;

// Entry point: a program is a list of function definitions
program: functionDefinition+ EOF;

functionDefinition: type ID '(' parameters? ')' '{' blockItem* '}';

parameters: parameter (',' parameter)*;
parameter: type ID;

type: 'int' | 'char' | 'bool';

blockItem: declaration | statement;

declaration: type ID ('=' expression)? ';';

statement:
    expressionStatement
    | ifStatement
    | whileStatement
    | forStatement
    | returnStatement
    | compoundStatement
    ;

expressionStatement: expression? ';';

ifStatement: 'if' '(' expression ')' statement ('else' statement)?;

whileStatement: 'while' '(' expression ')' statement;

// Simplified for statement for now
forStatement: 'for' '(' expression? ';' expression? ';' expression? ')' statement;

returnStatement: 'return' expression? ';';

compoundStatement: '{' blockItem* '}';

expression: assignmentExpression;

assignmentExpression: conditionalExpression (assignmentOperator conditionalExpression)*;

conditionalExpression: logicalOrExpression ('?' expression ':' conditionalExpression)?;

logicalOrExpression: logicalAndExpression ('||' logicalAndExpression)*;

logicalAndExpression: equalityExpression ('&&' equalityExpression)*;

equalityExpression: relationalExpression (('==' | '!=') relationalExpression)*;

relationalExpression: additiveExpression (('<' | '>' | '<=' | '>=') additiveExpression)*;

additiveExpression: multiplicativeExpression (('+' | '-') multiplicativeExpression)*;

multiplicativeExpression: unaryExpression (('*' | '/' | '%') unaryExpression)*;

unaryExpression:
    postfixExpression
    | ('++' | '--' | '+' | '-' | '!') unaryExpression
    ;

postfixExpression:
    primaryExpression
    | postfixExpression '(' argumentExpressionList? ')'
    ;

primaryExpression:
    ID
    | INTEGER
    | CHAR
    | STRING_LITERAL
    | 'true'
    | 'false'
    | '(' expression ')'
    ;

argumentExpressionList: assignmentExpression (',' assignmentExpression)*;

assignmentOperator: '=' | '*=' | '/=' | '%=' | '+=' | '-=';


// --- LEXER RULES ---
ID: [a-zA-Z_] [a-zA-Z_0-9]*;
INTEGER: [0-9]+;
CHAR: '\'' . '\'';
STRING_LITERAL: '"' ( ~('\\'|'"') | ('\\'.') )*? '"';

// Keywords are fragments that are pulled out by parser rules above
// This prevents them from being accidentally matched as IDs.
IF: 'if';
ELSE: 'else';
WHILE: 'while';
FOR: 'for';
RETURN: 'return';
INT: 'int';
CHAR_TYPE: 'char';
BOOL: 'bool';
TRUE: 'true';
FALSE: 'false';

WS: [ \t\r\n]+ -> skip; // skip spaces, tabs, newlines
COMMENT: '//' .*? '\n' -> skip; // skip single-line comments