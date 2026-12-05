# Ranking Methods

Notation: tf is the number of times term t occurs in
recipe d, df is the number of recipes that contain t,
and N is the number of recipes in the sample.

## Term Frequency (TF)

Each term in a recipe or query receives a log-scaled
term frequency weight.

$$
w_{t,d} = 1 + \ln tf_{t,d}
$$

The score is the cosine similarity between the query
weights and the recipe weights.

$$
score(q,d) = \frac{\sum_{t \in q \cap d} w_{t,q} \, w_{t,d}}
{\lVert q \rVert \, \lVert d \rVert}
$$

Here, the norms of q and d are the lengths of the
query and recipe weight vectors. Dividing by them
prevents long recipes from scoring higher only
because they contain more words.

## Term Frequency Inverse Document Frequency (TF-IDF)

TF-IDF multiplies the same weight by the inverse
document frequency.

$$
w_{t,d} = (1 + \ln tf_{t,d}) \cdot \ln\frac{N}{df_t}
$$

The score is the cosine similarity, as for TF.

Common terms such as "salt" receive low weights.
A term that occurs in every recipe receives a
weight of zero.

TF and TF-IDF both use log-scaled term frequency,
so the comparison between them isolates the IDF
factor.

## Okapi BM25

$$
score(q,d) = \sum_{t \in q} qtf_t \cdot IDF_t \cdot
\frac{tf_{t,d} \, (k_1 + 1)}
{tf_{t,d} + k_1 \left(1 - b + b \frac{|d|}{avgdl}\right)}
$$

$$
IDF_t = \ln\left(1 + \frac{N - df_t + 0.5}{df_t + 0.5}\right)
$$

Here, qtf is the number of times the term occurs in
the query, |d| is the number of terms in the recipe,
and avgdl is the average recipe length.

The parameters are k1 = 1.2 and b = 0.75.

Term frequency saturates, so repeating a word adds
less each time. The parameter b adjusts for recipe
length.

## Verification

Scores from all three methods were compared with
an independent implementation using scikit-learn
and NumPy. The largest difference was below 1e-14.
