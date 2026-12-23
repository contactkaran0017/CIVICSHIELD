#include "civic_engine.h"
#include <ctype.h>
#include <string.h>

static int contains_word(const char *text, const char *word) {
    char lower[2048];
    size_t i, n = strlen(text);
    if (n >= sizeof(lower)) n = sizeof(lower)-1;
    for (i=0; i<n; i++) lower[i] = (char)tolower((unsigned char)text[i]);
    lower[n] = '\0';
    return strstr(lower, word) != NULL;
}

int civic_priority(int category_code, const char *text, int repeat_count) {
    int category_points = 5, urgency_points = 0, repeat_points;
    const char *urgent[] = {"flooding","danger","sparking","fire","collapse","accident"};
    int i;
    switch(category_code) {
        case 1: category_points=15; break;
        case 2: category_points=8; break;
        case 3: category_points=12; break;
        case 4: category_points=12; break;
        case 5: category_points=20; break;
        default: category_points=5;
    }
    for(i=0; i<6; i++) if(contains_word(text, urgent[i])) urgency_points += 5;
    if(urgency_points > 25) urgency_points = 25;
    if(repeat_count < 0) repeat_count=0;
    if(repeat_count > 25) repeat_count=25;
    repeat_points=repeat_count;
    return category_points + urgency_points + repeat_points + 10 > 100 ? 100 :
           category_points + urgency_points + repeat_points + 10;
}

static int is_word_char(char c) { return isalnum((unsigned char)c) != 0; }

static int has_token(const char *text, const char *token) {
    const char *p=text;
    size_t n=strlen(token);
    while(*p) {
        while(*p && !is_word_char(*p)) p++;
        const char *start=p;
        while(*p && is_word_char(*p)) p++;
        if((size_t)(p-start)==n) {
            size_t i; int same=1;
            for(i=0;i<n;i++) if(tolower((unsigned char)start[i]) != tolower((unsigned char)token[i])) same=0;
            if(same) return 1;
        }
    }
    return 0;
}

int civic_similarity(const char *a, const char *b) {
    char tokens[256][64];
    int count=0, shared=0, i;
    const char *p=a;
    while(*p && count<256) {
        char word[64]; int n=0;
        while(*p && !is_word_char(*p)) p++;
        while(*p && is_word_char(*p)) {
            if(n<63) word[n++]=(char)tolower((unsigned char)*p);
            p++;
        }
        word[n]='\0';
        if(n>2 && strcmp(word,"the") && strcmp(word,"and") && strcmp(word,"near") &&
           strcmp(word,"with") && strcmp(word,"for") && strcmp(word,"from")) {
            int exists=0;
            for(i=0;i<count;i++) if(strcmp(tokens[i],word)==0) exists=1;
            if(!exists) strcpy(tokens[count++],word);
        }
    }
    if(count==0) return 0;
    for(i=0;i<count;i++) if(has_token(b,tokens[i])) shared++;
    /* Approximate Jaccard: count A's unique tokens found in B over A+B unique tokens. */
    {
        int b_unique=0; const char *q=b;
        char seen[256][64]; int seen_n=0;
        while(*q && seen_n<256) {
            char w[64]; int n=0, dup=0, j;
            while(*q && !is_word_char(*q)) q++;
            while(*q && is_word_char(*q)) { if(n<63) w[n++]=(char)tolower((unsigned char)*q); q++; }
            w[n]='\0';
            if(n<=2 || !strcmp(w,"the") || !strcmp(w,"and") || !strcmp(w,"near") ||
               !strcmp(w,"with") || !strcmp(w,"for") || !strcmp(w,"from")) continue;
            for(j=0;j<seen_n;j++) if(!strcmp(seen[j],w)) dup=1;
            if(!dup) { strcpy(seen[seen_n++],w); b_unique++; }
        }
        int union_count=count+b_unique-shared;
        return union_count ? (100*shared/union_count) : 0;
    }
}
